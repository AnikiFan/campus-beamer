#!/usr/bin/env python3
# Part of Campus Beamer. See LICENSE for the GNU GPL v3 notice.
"""Retire only unchanged exports owned by an earlier successful private build."""
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from tempfile import NamedTemporaryFile

import pymupdf
from images_to_ppt import pdf_info_string

BUILD = Path('build')
STATE = BUILD / '.campus-outputs.json'
OUTPUTS = {
    'pdf': (),
    'draft': (),
    'pptx': ('pptx', 'notes.pdf', 'slides.pdf'),
    'pptx-editable': ('editable.pptx', 'editable.text-report.json', 'editable-slides.pdf', 'notes.pdf'),
    'pptx-interactive': ('interactive.pptm', 'interactive.report.json'),
    'html': ('html', 'html-slides.pdf'),
}
PREVIEW = re.compile(r'page-\d{4,}\.png|contact-\d{3,}\.png|index\.html|report\.(?:txt|json)')


def digest(path):
    result = sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            result.update(block)
    return result.hexdigest()


def revision(source):
    """Ignore PDF creation timestamps. Include TeX inputs, notes and Biber sources."""
    root = Path.cwd()
    inputs = {source.absolute(), (BUILD / (source.stem + '.notes.json')).absolute()}
    inputs.update(root.glob('bibliography/**/*.bib'))
    for line in (BUILD / 'main.fls').read_text(errors='replace').splitlines():
        if line.startswith('INPUT '):
            path = Path(line[6:]).absolute()
            if path.is_relative_to(root) and not path.is_relative_to(root / BUILD):
                inputs.add(path)
    key = sha256(date.today().isoformat().encode())
    for path in sorted(inputs):
        if path.is_file():
            key.update(str(path.relative_to(root) if path.is_relative_to(root) else path).encode())
            key.update(digest(path).encode())
    return key.hexdigest()


def record(target, source):
    if BUILD.is_symlink() or STATE.is_symlink():
        return
    try:
        previous = json.loads(STATE.read_text()) if STATE.is_file() else {}
    except ValueError:
        previous = {}
    if not isinstance(previous, dict) or not isinstance(previous.get('files'), dict):
        previous = {}
    # The interactive converter runs immediately after pptx-editable cleans .fls.
    if target == 'pptx-interactive' and not previous.get('revision'):
        return
    current = previous['revision'] if target == 'pptx-interactive' else revision(source)
    produced = {BUILD / ('main.' + ext) for ext in OUTPUTS[target]}
    if target in ('pptx', 'pptx-editable'):
        with pymupdf.open(BUILD / 'main.pdf') as pdf:
            layout = pdf_info_string(pdf, 'CampusNotesLayout')
        if not layout:
            produced.discard(BUILD / 'main.notes.pdf')
        if layout != 'right':
            produced.discard(BUILD / 'main.slides.pdf')
    paths = {BUILD / ('main.' + ext) for suffixes in OUTPUTS.values() for ext in suffixes}
    draft = BUILD / 'draft/main'
    if not draft.parent.is_symlink() and not draft.is_symlink() and draft.is_dir():
        previews = {p for p in draft.iterdir() if PREVIEW.fullmatch(p.name)}
        paths.update(previews)
        if target == 'draft':
            produced.update(previews)
    # Iterate the allowlist, never paths supplied by a manifest. A manual edit
    # or an untracked historical file is not evidence of build ownership.
    tracked = {}
    for path in sorted(paths):
        if path.is_symlink() or not path.is_file():
            continue
        name = str(path)
        old = previous.get('files', {}).get(name)
        if path in produced:
            tracked[name] = digest(path)
        elif old and previous.get('revision') == current:
            tracked[name] = old
        elif old and digest(path) == old:
            path.unlink()
            print(f'Removed outdated export: {path}')
    state = {'revision': current, 'files': tracked}
    with NamedTemporaryFile('w', dir=BUILD, delete=False) as temp:
        json.dump(state, temp, indent=2)
    Path(temp.name).replace(STATE)


if __name__ == '__main__':
    record(sys.argv[1], Path(sys.argv[2]))
