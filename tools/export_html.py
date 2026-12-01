# SPDX-License-Identifier: GPL-3.0-or-later
"""Bundle an authored HTML deck with Campus styles, identity assets and controls."""
import argparse
import base64
import mimetypes
from pathlib import Path
import re

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
MARKER = '<!-- campus-player -->'


def identity_url(profile_dir, profile, command):
    pattern = r'\\newcommand\{\\' + command + r'\}\{\\campusthemedir/([^{}]+)\}'
    match = re.search(pattern, profile)
    if not match:
        raise ValueError(f'No local {command} asset defined in {profile_dir}/profile.tex')
    path = profile_dir / match[1]
    paths = [path] if path.suffix else [path.with_suffix(ext) for ext in ('.pdf', '.png', '.svg')]
    for path in paths:
        if path.is_file():
            if path.suffix == '.pdf':
                with pymupdf.open(path) as document:
                    data = document[0].get_svg_image().encode()
                mime = 'image/svg+xml'
            else:
                data = path.read_bytes()
                mime = mimetypes.guess_type(path)[0]
            return f'url("data:{mime};base64,{base64.b64encode(data).decode()}")'
    raise ValueError(f'Missing {command} artwork for {profile_dir.name}. Install its theme assets first.')


def theme_css(name):
    if not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_-]*', name):
        raise ValueError(f'Invalid theme name: {name}')
    folder = ROOT / 'theme' / name
    profile = re.sub(r'%[^\n]*', '', (folder / 'profile.tex').read_text())
    values = {}
    for role, model, color in re.findall(r'\\definecolor\{(\w+)\}\{([^}]+)\}\{([^}]+)\}', profile):
        if model == 'HTML' and re.fullmatch(r'[\da-fA-F]{6}', color):
            values[role] = '#' + color
        elif model.split('/')[0] == 'RGB':
            values[role] = 'rgb(' + color.split('/')[0] + ')'
    for role, target in re.findall(r'\\colorlet\{(\w+)\}\{(\w+)\}', profile):
        values[role] = f'var(--{target})'
    if 'maincolor' not in values:
        raise ValueError('The HTML theme requires an HTML or RGB maincolor.')
    for prop, cmd in [('emblem', 'schoolemblemondark'), ('wordmark', 'schoolwordmarkondark')]:
        values[prop] = identity_url(folder, profile, cmd)
    return ':root{' + ''.join(f'--{key}:{val};' for key, val in values.items()) + '}'


def embed_media(match):
    """Resolve an explicitly marked project asset into a portable media URL."""
    path = (ROOT / match['path']).resolve()
    mime = mimetypes.guess_type(path)[0] or ''
    if (not any(path.is_relative_to(ROOT / folder) for folder in ('assets', 'materials', 'examples'))
            or mime.partition('/')[0] not in ('audio', 'video', 'image')):
        raise ValueError(f'Expected a local presentation media file: {match["path"]}')
    encoded = base64.b64encode(path.read_bytes()).decode('ascii')
    return f'src="data:{mime};base64,{encoded}"'


def build(source, theme, aspect):
    contents = source.read_text(encoding='utf-8')
    if contents.count(MARKER) != 1:
        raise ValueError(f'Place {MARKER} once in the head of your HTML source.')
    contents = re.sub(r'(?<=\s)src="campus-asset:(?P<path>[^"<>]+)"', embed_media, contents)
    assets = ROOT / 'theme/html'
    css = (assets / 'campus.css').read_text() + (assets / 'overview.css').read_text()
    js = (assets / 'overview.js').read_text() + (assets / 'campus.js').read_text()
    ratio = '4 / 3' if aspect == '43' else '16 / 9'
    player = f'<style>{css}\n{theme_css(theme)}\n:root{{--ratio:{ratio}}}</style>\n<script>{js}</script>'
    output = Path('build') / source.with_suffix('.html').name
    if source.resolve() == output.resolve():
        raise ValueError('Place the source HTML outside the build directory.')
    output.parent.mkdir(exist_ok=True)
    output.write_text(contents.replace(MARKER, player), encoding='utf-8')
    print(f'HTML presentation: {output}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('--theme', default='general')
    parser.add_argument('--aspect', choices=('169', '43'), default='169')
    args = parser.parse_args()
    build(args.source, args.theme, args.aspect)
