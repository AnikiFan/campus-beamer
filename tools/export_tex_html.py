# SPDX-License-Identifier: GPL-3.0-or-later
"""Publish TeX slides as offline HTML, preserving the typeset page geometry."""
import argparse
import base64
from html import escape
from pathlib import Path
import re
import tempfile

from lxml import etree
import pymupdf

from export_presentation import clean_variant, render_variant
from images_to_ppt import (local_video_for_link, pdf_info_string, resolve_internal_link,
                           video_placeholder_rect)

SVG = '{http://www.w3.org/2000/svg}'
HREF = '{http://www.w3.org/1999/xlink}href'


def page_svg(page, glyphs):
    """Share repeated glyph outlines; isolate other SVG IDs between slides."""
    root = etree.fromstring(page.get_svg_image().encode(), etree.XMLParser(huge_tree=True))
    root.set('aria-hidden', 'true')
    ids = {}
    for node in list(root.iterfind('.//*[@id]')):
        key = node.get('id')
        if key.startswith('font_') and node.tag == SVG+'path' and set(node.attrib) == {'id', 'd'}:
            ids[key] = glyphs.setdefault(node.get('d'), f'g{len(glyphs)}')
            node.getparent().remove(node)
        else:
            ids[key] = f'p{page.number}-{key}'
            node.set('id', ids[key])
    for node in root.iter():
        for key, value in node.attrib.items():
            if key == HREF and value.startswith('#'):
                node.set(key, '#' + ids[value[1:]])
            elif 'url(#' in value:
                node.set(key, re.sub(r'url\(#([^)]*)\)', lambda m: 'url(#'+ids[m[1]]+')', value))
    return etree.tostring(root, encoding='unicode')


def position(rect, page):
    return (f'left:{100*rect.x0/page.width:.5f}%;top:{100*rect.y0/page.height:.5f}%;'
            f'width:{100*rect.width/page.width:.5f}%;height:{100*rect.height/page.height:.5f}%')


def selectable_text(page):
    blocks = page.get_text('dict', flags=pymupdf.TEXTFLAGS_DICT & ~pymupdf.TEXT_PRESERVE_IMAGES)['blocks']
    for block in blocks:
        for line in block.get('lines', []):
            for span in line['spans']:
                rect = pymupdf.Rect(span['bbox']) * page.rotation_matrix
                size = 100*span['size']/page.rect.width
                yield f'<span class="text" style="{position(rect,page.rect)};font-size:{size:.4f}cqw">{escape(span["text"])}</span>'


def html_actions(page, destinations, pdf_path):
    pdf = page.parent
    for link in page.get_links():
        rect = link['from'] & page.rect
        if rect.is_empty:
            continue
        style = position(rect, page.rect)
        uri = link.get('uri', '')
        if uri.startswith(('campus-widget:', 'campus-widget-live:')):
            mode, _, filename = uri.partition(':')
            path = Path(filename).resolve()
            if path.suffix.lower() != '.html' or not any(path.is_relative_to(Path(d).resolve()) for d in ('examples','materials')):
                raise ValueError(f'Invalid HTML widget path: {path}')
            srcdoc = escape(path.read_text(encoding='utf-8'), quote=True)
            autoload = ' data-autoload' if mode == 'campus-widget-live' else ''
            yield (f'<button class="hit widget"{autoload} style="{style}" title="打开交互演示" aria-label="打开交互演示"></button>'
                   f'<template><iframe class="hit" style="{style}" sandbox="allow-scripts" title="交互演示" srcdoc="{srcdoc}"></iframe></template>')
            continue
        target = resolve_internal_link(link, page.number, len(pdf), destinations)
        if target is not None:
            yield f'<a class="hit" style="{style}" href="#slide-{target+1}" aria-label="第 {target+1} 页"></a>'
        elif uri.lower().startswith(('http://','https://','mailto:')):
            url = escape(uri, quote=True)
            yield f'<a class="hit" style="{style}" target="_blank" rel="noopener noreferrer" href="{url}" aria-label="{url}"></a>'
        else:
            video = local_video_for_link(link, pdf_path)
            if video:
                path, mime = video
                rect = video_placeholder_rect(page, rect) & page.rect
                data = base64.b64encode(path.read_bytes()).decode()
                yield (f'<button class="hit movie" style="{position(rect,page.rect)}" title="播放视频" aria-label="播放视频"></button>'
                       f'<template><video class="hit" style="{position(rect,page.rect)}" controls playsinline src="data:{mime};base64,{data}"></video></template>')
    commands = {'/GoBack': ('back', '历史后退'), '/GoForward': ('forward', '历史前进'),
                '/ShowThumbs': ('overview', '幻灯片总览'), '/Find': ('search', '查找'), '/FullScreen': ('full', '切换全屏')}
    for xref, kind, _ in page.annot_xrefs():
        if kind != pymupdf.PDF_ANNOT_LINK or pdf.xref_get_key(xref,'A/S')[1] != '/Named':
            continue
        command = commands.get(pdf.xref_get_key(xref,'A/N')[1])
        if command:
            action, label = command
            rect = pymupdf.Rect([float(v) for v in pdf.xref_get_key(xref,'Rect')[1].strip('[]').split()])
            rect = rect * page.transformation_matrix * page.rotation_matrix
            yield f'<button class="hit" style="{position(rect,page.rect)}" data-command="{action}" aria-label="{label}" title="{label}"></button>'


def export(source, latexmk, *, main_output=False):
    companion = render_variant(source, 'html', latexmk, main_output=main_output)
    pdf_path = Path('build') / ('main.pdf' if main_output else source.stem + '.pdf')
    output = pdf_path.with_suffix('.html')
    player = Path(__file__).with_name('templates').joinpath('tex-player.html').read_text(encoding='utf-8')
    assets = Path(__file__).resolve().parents[1] / 'theme/html'
    player = player.replace('/* OVERVIEW CSS */', (assets / 'overview.css').read_text())
    player = player.replace('/* OVERVIEW JS */', (assets / 'overview.js').read_text())
    glyphs = {}
    with pymupdf.open(pdf_path) as original, pymupdf.open(companion) as meta:
        # The regular build has the exact published appearance, including video posters.
        # A talk with a notes screen uses the audience-only render instead.
        visuals = meta if pdf_info_string(original, 'CampusNotesLayout') == 'right' else original
        if len(visuals) != len(meta):
            raise ValueError('The slides and HTML annotation render differ in page count.')
        before, after = player.split('<!-- PAGES -->')
        destinations = meta.resolve_names()
        with tempfile.NamedTemporaryFile(dir=output.parent, mode='w', encoding='utf-8', delete=False) as stream:
            temp = Path(stream.name)
            try:
                stream.write(before.replace('<!-- TITLE -->',escape(original.metadata.get('title') or source.stem)))
                for page, annotations in zip(visuals, meta):
                    if page.rect != annotations.rect:
                        raise ValueError(f'Page {page.number+1} differs in size between renders.')
                    hidden = ' hidden' if page.number else ''
                    scale = 800 / page.rect.width
                    pixmap = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), annots=False)
                    thumbnail = base64.b64encode(pixmap.pil_tobytes(format='WEBP', quality=82)).decode('ascii')
                    stream.write(f'<section data-preview="data:image/webp;base64,{thumbnail}" id="slide-{page.number+1}" data-ratio="{page.rect.width/page.rect.height}"{hidden}>')
                    stream.write(page_svg(page, glyphs))
                    stream.writelines(selectable_text(annotations))
                    stream.writelines(html_actions(annotations,destinations,pdf_path))
                    stream.write('</section>\n')
                stream.write('<svg class="glyphs" aria-hidden="true"><defs>')
                for path, name in glyphs.items():
                    stream.write(f'<path id="{name}" d="{escape(path,quote=True)}"/>')
                stream.write('</defs></svg>'+after)
            except BaseException:
                temp.unlink(missing_ok=True)
                raise
        temp.replace(output)
    clean_variant(companion, latexmk)
    print(f'HTML slide show: {output}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('--latexmk', default='latexmk')
    parser.add_argument('--main-output', action='store_true')
    args = parser.parse_args()
    export(args.source, args.latexmk, main_output=args.main_output)
