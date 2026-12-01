#!/usr/bin/env python3
# Copyright (C) 2026 Xiao Fan <xiaofan140@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later
"""Add original, source-only VBA navigation to a separate experimental PPTM.

Only the OOXML parts needed for macro actions are changed. The editable PPTX,
its media, notes and ordinary slide links remain intact. No macros are run and
no application trust settings are changed by this exporter.
"""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import posixpath
import tempfile
from zipfile import ZipFile

from lxml import etree
import pymupdf

from vba_project import build_vba_project

NS = dict(p='http://schemas.openxmlformats.org/presentationml/2006/main',
          a='http://schemas.openxmlformats.org/drawingml/2006/main',
          r='http://schemas.openxmlformats.org/officeDocument/2006/relationships',
          rel='http://schemas.openxmlformats.org/package/2006/relationships',
          ct='http://schemas.openxmlformats.org/package/2006/content-types')
VBA_REL = 'http://schemas.microsoft.com/office/2006/relationships/vbaProject'
VBA_TYPE = 'application/vnd.ms-office.vbaProject'
PPTM_TYPE = 'application/vnd.ms-powerpoint.presentation.macroEnabled.main+xml'
ACTIONS = {'/GoBack': 'CampusBack', '/Find': 'CampusSearch', '/GoForward': 'CampusForward',
           '/ShowThumbs': 'CampusOverview', '/FullScreen': 'CampusFullScreen'}


def tag(name):
    prefix, local = name.split(':')
    return '{' + NS[prefix] + '}' + local


def element(qualified_name, **attrs):
    return etree.Element(tag(qualified_name), {key: str(value) for key, value in attrs.items()})


def xml(data):
    return etree.fromstring(data, etree.XMLParser(resolve_entities=False, no_network=True))


def encode(node):
    return etree.tostring(node, xml_declaration=True, encoding='UTF-8', standalone=True)


def macro_click(properties, name, tooltip):
    if properties.find(tag('a:hlinkClick')) is not None:
        raise ValueError('Refusing to replace an existing action on the cover emblem.')
    click = element('a:hlinkClick', action='ppaction://macro?name=' + name, tooltip=tooltip)
    click.set(tag('r:id'), '')
    properties.append(click)


def footer_parent(tree, bounds):
    """Keep controls in the editable footer group, in its local coordinates."""
    x, y, w, h = bounds
    for group in tree.findall(tag('p:grpSp')):
        name = group.find('p:nvGrpSpPr/p:cNvPr', NS).get('name', '')
        if not name.startswith('Template group: footer-'):
            continue
        transform = group.find('p:grpSpPr/a:xfrm', NS)
        if transform is None:
            continue
        off, ext = transform.find(tag('a:off')), transform.find(tag('a:ext'))
        child_off, child_ext = transform.find(tag('a:chOff')), transform.find(tag('a:chExt'))
        if any(v is None for v in (off, ext, child_off, child_ext)):
            continue
        gx, gy, gw, gh = (int(off.get('x')), int(off.get('y')),
                          int(ext.get('cx')), int(ext.get('cy')))
        if gw > 0 and gh > 0 and gx <= x and gy <= y and x+w <= gx+gw and y+h <= gy+gh:
            sx, sy = int(child_ext.get('cx'))/gw, int(child_ext.get('cy'))/gh
            return group, (round(int(child_off.get('x'))+(x-gx)*sx),
                           round(int(child_off.get('y'))+(y-gy)*sy), round(w*sx), round(h*sy))
    return tree, bounds


def add_control(tree, bounds, action, shape_id):
    parent, (x, y, w, h) = footer_parent(tree, bounds)
    shape = element('p:sp')
    nv = element('p:nvSpPr')
    properties = element('p:cNvPr', id=shape_id, name='Campus macro: '+action)
    tooltip = {'CampusBack': 'Back in viewing history', 'CampusForward': 'Forward in viewing history',
               'CampusOverview': 'See all slides', 'CampusSearch': 'Search slide text', 'CampusFullScreen': 'Present full screen'}[action]
    macro_click(properties, action, tooltip)
    nv.extend((properties, element('p:cNvSpPr'), element('p:nvPr')))
    shape.append(nv)
    properties = element('p:spPr')
    transform = element('a:xfrm')
    transform.extend((element('a:off', x=x, y=y), element('a:ext', cx=w, cy=h)))
    geometry = element('a:prstGeom', prst='rect')
    geometry.append(element('a:avLst'))
    fill = element('a:solidFill')
    color = element('a:srgbClr', val='FFFFFF')
    # Same near-transparent fill as normal exporter hotspots for hit testing.
    color.append(element('a:alpha', val='1000'))
    fill.append(color)
    line = element('a:ln')
    line.append(element('a:noFill'))
    properties.extend((transform, geometry, fill, line, element('a:effectLst')))
    shape.append(properties)
    extension = parent.find(tag('p:extLst'))
    if extension is None:
        parent.append(shape)
    else:
        parent.insert(parent.index(extension), shape)


def export_interactive(pptx_path, pdf_path, output_path):
    pptx_path, pdf_path, output_path = map(Path, (pptx_path, pdf_path, output_path))
    if output_path.resolve() in (pptx_path.resolve(), pdf_path.resolve()):
        raise ValueError('Interactive output must not overwrite an input.')
    if output_path.suffix.lower() != '.pptm':
        raise ValueError('Interactive output must use the .pptm extension.')
    with ZipFile(pptx_path) as original:
        entries = original.infolist()
        if len(entries) != len(set(original.namelist())):
            raise ValueError('Duplicate ZIP parts are not supported.')
        parts = {info.filename: original.read(info.filename) for info in entries}
    content = xml(parts['[Content_Types].xml'])
    rels = xml(parts['ppt/_rels/presentation.xml.rels'])
    if any('vbaproject' in name.lower() for name in parts) or any(
            node.get('Type') == VBA_REL for node in rels) or any(
            'macroEnabled' in node.get('ContentType', '') for node in content):
        raise ValueError('Input must be a macro-free PPTX; existing macros are not replaced.')
    presentation = xml(parts['ppt/presentation.xml'])
    size = presentation.find(tag('p:sldSz'))
    width, height = int(size.get('cx')), int(size.get('cy'))
    targets = {node.get('Id'): node for node in rels}
    paths = []
    for slide in presentation.findall('p:sldIdLst/p:sldId', NS):
        relation = targets[slide.get(tag('r:id'))]
        path = posixpath.normpath(posixpath.join('ppt', relation.get('Target')))
        if relation.get('TargetMode') == 'External' or not path.startswith('ppt/slides/') or path not in parts:
            raise ValueError('Invalid slide relationship target.')
        paths.append(path)
    counts = Counter()
    cover_enabled = False
    with pymupdf.open(pdf_path) as pdf:
        if len(pdf) != len(paths):
            raise ValueError('PDF and PPTX slide counts differ; export the matching editable version first.')
        for index, (page, path) in enumerate(zip(pdf, paths)):
            slide = xml(parts[path])
            tree = slide.find(tag('p:cSld')).find(tag('p:spTree'))
            shape_id = max((int(n.get('id')) for n in slide.iter(tag('p:cNvPr'))), default=0) + 1
            scale = min(width/page.rect.width, height/page.rect.height)
            left, top = (width-page.rect.width*scale)/2, (height-page.rect.height*scale)/2
            for xref, kind, _ in page.annot_xrefs():
                action = ACTIONS.get(pdf.xref_get_key(xref, 'A/N')[1])
                if (kind != pymupdf.PDF_ANNOT_LINK or action is None
                        or pdf.xref_get_key(xref, 'A/S')[1] != '/Named'
                        or pdf.xref_get_key(xref, 'A/Next')[0] != 'null'
                        or pdf.xref_get_key(xref, 'AA')[0] != 'null'):
                    continue
                raw = pdf.xref_get_key(xref, 'Rect')[1]
                rect = pymupdf.Rect([float(v) for v in raw.strip('[]').split()])
                rect = rect * page.transformation_matrix * page.rotation_matrix
                rect &= page.rect
                if rect.is_empty or rect.is_infinite:
                    raise ValueError('Invalid macro control rectangle.')
                bounds = (round(left+rect.x0*scale), round(top+rect.y0*scale),
                          round(rect.width*scale), round(rect.height*scale))
                add_control(tree, bounds, action, shape_id)
                shape_id += 1
                counts[action] += 1
            if index == 0:
                for node in slide.iter(tag('p:cNvPr')):
                    if node.get('name') == 'Emblem':
                        macro_click(node, 'CampusEnable', 'Enable viewing history for this slide show')
                        cover_enabled = True
                        break
            parts[path] = encode(slide)
    if not counts:
        raise ValueError('No supported footer controls found in the PDF.')
    project = build_vba_project()
    if not project:
        raise ValueError('VBA project is empty.')
    parts['ppt/vbaProject.bin'] = project
    for node in content:
        if node.get('PartName') == '/ppt/presentation.xml':
            node.set('ContentType', PPTM_TYPE)
    content.append(element('ct:Override', PartName='/ppt/vbaProject.bin', ContentType=VBA_TYPE))
    used = {node.get('Id') for node in rels}
    number = 1
    while 'rIdCampusVBA'+str(number) in used:
        number += 1
    rels.append(element('rel:Relationship', Id='rIdCampusVBA'+str(number), Type=VBA_REL, Target='vbaProject.bin'))
    parts['[Content_Types].xml'] = encode(content)
    parts['ppt/_rels/presentation.xml.rels'] = encode(rels)
    report = dict(mode='interactive-experimental', slides=len(paths), controls=dict(counts),
                  cover_initializes_history=cover_enabled,
                  input_sha256=hashlib.sha256(pptx_path.read_bytes()).hexdigest(),
                  pdf_sha256=hashlib.sha256(pdf_path.read_bytes()).hexdigest(),
                  vba_sha256=hashlib.sha256(project).hexdigest(),
                  runtime_verified=False)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(prefix='.'+output_path.stem, suffix='.pptm', dir=output_path.parent)
    os.close(fd)
    try:
        with ZipFile(temp, 'w') as result:
            for info in entries:
                result.writestr(info, parts[info.filename])
            result.writestr('ppt/vbaProject.bin', project)
        os.replace(temp, output_path)
    finally:
        Path(temp).unlink(missing_ok=True)
    output_path.with_suffix('.report.json').write_text(json.dumps(report, indent=2)+'\n')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pptx', type=Path)
    parser.add_argument('pdf', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    report = export_interactive(args.pptx, args.pdf, args.output)
    print(f'Experimental interactive presentation: {args.output}')
    print(f"Macro controls: {report['controls']}; PowerPoint execution is not verified by packaging.")


if __name__ == '__main__':
    main()
