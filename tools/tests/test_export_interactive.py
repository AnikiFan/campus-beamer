# Copyright (C) 2026 Xiao Fan <xiaofan140@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later
"""Package-level checks for the optional macro-enabled presentation export."""
from contextlib import redirect_stdout
from io import BytesIO, StringIO
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile, ZIP_DEFLATED

from lxml import etree
from PIL import Image
import pymupdf
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Pt

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import export_interactive as interactive


NS = {
    'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
    'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
    'rel': 'http://schemas.openxmlformats.org/package/2006/relationships',
    'ct': 'http://schemas.openxmlformats.org/package/2006/content-types',
}
MACROS = {'GoBack': 'CampusBack', 'Find': 'CampusSearch', 'GoForward': 'CampusForward', 'ShowThumbs': 'CampusOverview', 'FullScreen': 'CampusFullScreen'}
# A stub isolates ZIP/button tests from the independently tested VBA writer.
VBA_PROJECT = b'original-test-vba-project'


class InteractiveExportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.pptx = self.root / 'slides.editable.pptx'
        self.pdf = self.root / 'slides.editable-slides.pdf'
        self.output = self.root / 'slides.interactive.pptm'

    def fixture(self, *, pdf_pages=2, grouped=False):
        """A real 4:3 package with notes, media and an unrelated working link."""
        deck = Presentation()
        deck.slide_width, deck.slide_height = Pt(400), Pt(300)
        cover = deck.slides.add_slide(deck.slide_layouts[6])
        body = deck.slides.add_slide(deck.slide_layouts[6])
        image = BytesIO()
        Image.new('RGBA', (12, 12), (255, 255, 255, 255)).save(image, format='PNG')
        image.seek(0)
        emblem = cover.shapes.add_picture(image, Pt(18), Pt(0), Pt(30), Pt(30))
        emblem.name = 'Emblem'
        cover.shapes.add_textbox(Pt(20), Pt(90), Pt(300), Pt(30)).text = 'Cover title'
        source_link = body.shapes.add_textbox(Pt(20), Pt(60), Pt(200), Pt(25))
        source_link.text = 'An existing external link'
        source_link.click_action.hyperlink.address = 'https://example.org/paper#results'
        if grouped:
            band = body.shapes.add_shape(MSO_SHAPE.RECTANGLE, Pt(0), Pt(280),
                                         Pt(400), Pt(20))
            label = body.shapes.add_textbox(Pt(20), Pt(282), Pt(30), Pt(12))
            label.text = '2/2'
            group = body.shapes.add_group_shape([band, label])
            group.name = 'Template group: footer-test'
        for index, slide in enumerate(deck.slides, 1):
            slide.notes_slide.notes_text_frame.text = f'Native speaker note {index}'
        deck.save(self.pptx)
        self.rects = {}
        with pymupdf.open() as doc:
            for _ in range(pdf_pages):
                # Half-size PDF exercises fitting into the exported slide size.
                doc.new_page(width=200, height=150)
            if pdf_pages >= 2:
                page = doc[1]
                for index, action in enumerate(MACROS):
                    rect = pymupdf.Rect(30 + index * 11, 142, 38 + index * 11, 148)
                    page.insert_link({'kind': pymupdf.LINK_URI, 'from': rect,
                                      'uri': 'https://placeholder.invalid'})
                    page = doc.reload_page(page)
                    xref = page.annot_xrefs()[-1][0]
                    doc.xref_set_key(xref, 'A', f'<< /S /Named /N /{action} >>')
                    self.rects[MACROS[action]] = rect
            doc.save(self.pdf)

    def export(self):
        with patch.object(interactive, 'build_vba_project', return_value=VBA_PROJECT), \
                redirect_stdout(StringIO()):
            return interactive.export_interactive(self.pptx, self.pdf, self.output)

    @staticmethod
    def entries(path):
        with ZipFile(path) as package:
            return {name: package.read(name) for name in package.namelist()}

    def test_macros_and_buttons_preserve_source_notes_media_and_existing_links(self):
        self.fixture()
        source, pdf = self.pptx.read_bytes(), self.pdf.read_bytes()
        before = self.entries(self.pptx)
        report = self.export()
        self.assertIsInstance(report, dict)
        self.assertEqual(self.pptx.read_bytes(), source)
        self.assertEqual(self.pdf.read_bytes(), pdf)
        after = self.entries(self.output)
        self.assertEqual(after['ppt/vbaProject.bin'], VBA_PROJECT)
        changed = {'[Content_Types].xml', 'ppt/_rels/presentation.xml.rels',
                   'ppt/slides/slide1.xml', 'ppt/slides/slide2.xml'}
        for name, data in before.items():
            if name not in changed:
                self.assertEqual(after[name], data, name)
        content_types = etree.fromstring(after['[Content_Types].xml'])
        main_type = content_types.xpath("ct:Override[@PartName='/ppt/presentation.xml']/@ContentType", namespaces=NS)
        self.assertEqual(main_type, ['application/vnd.ms-powerpoint.presentation.macroEnabled.main+xml'])
        macro_types = content_types.xpath("ct:Override[@PartName='/ppt/vbaProject.bin']/@ContentType", namespaces=NS)
        macro_types += content_types.xpath("ct:Default[@Extension='bin']/@ContentType", namespaces=NS)
        self.assertIn('application/vnd.ms-office.vbaProject', macro_types)
        rels = etree.fromstring(after['ppt/_rels/presentation.xml.rels'])
        macro_rels = [rel for rel in rels if rel.get('Type', '').endswith('/vbaProject')]
        self.assertEqual(len(macro_rels), 1)
        self.assertIn(macro_rels[0].get('Target'), ('vbaProject.bin', '/ppt/vbaProject.bin'))
        self.assertEqual(len({rel.get('Id') for rel in rels}), len(rels))
        deck = Presentation(self.output)
        self.assertEqual(len(deck.slides), 2)
        self.assertIn('Native speaker note 1', deck.slides[0].notes_slide.notes_text_frame.text)
        self.assertIn('Native speaker note 2', deck.slides[1].notes_slide.notes_text_frame.text)
        cover = etree.fromstring(after['ppt/slides/slide1.xml'])
        click = cover.xpath("//p:cNvPr[@name='Emblem']/a:hlinkClick/@action", namespaces=NS)
        self.assertEqual(click, ['ppaction://macro?name=CampusEnable'])

    def test_macro_hit_areas_match_pdf_positions_in_four_three_deck(self):
        self.fixture()
        self.export()
        with ZipFile(self.output) as package:
            root = etree.fromstring(package.read('ppt/slides/slide2.xml'))
        found = {}
        for shape in root.xpath('//p:sp', namespaces=NS):
            actions = shape.xpath('p:nvSpPr/p:cNvPr/a:hlinkClick/@action', namespaces=NS)
            if not actions or not actions[0].startswith('ppaction://macro?name='):
                continue
            macro = actions[0].split('=', 1)[1]
            offset = shape.find('p:spPr/a:xfrm/a:off', NS)
            extent = shape.find('p:spPr/a:xfrm/a:ext', NS)
            found[macro] = (int(offset.get('x')), int(offset.get('y')),
                            int(extent.get('cx')), int(extent.get('cy')))
            # Near-transparent fill/no visible line keeps the existing icons visible.
            alpha = shape.xpath('p:spPr/a:solidFill/*/a:alpha/@val', namespaces=NS)
            no_fill = shape.find('p:spPr/a:noFill', NS)
            self.assertTrue((len(alpha) == 1 and int(alpha[0]) <= 1000) or no_fill is not None)
        self.assertEqual(set(found), set(MACROS.values()))
        for macro, rect in self.rects.items():
            expected = tuple(round(value * 2 * 12700) for value in (rect.x0, rect.y0, rect.width, rect.height))
            self.assertEqual(found[macro], expected)
        ids = root.xpath('//p:cNvPr/@id', namespaces=NS)
        self.assertEqual(len(set(ids)), len(ids))

    def test_footer_buttons_move_with_existing_footer_group(self):
        self.fixture(grouped=True)
        self.export()
        with ZipFile(self.output) as package:
            root = etree.fromstring(package.read('ppt/slides/slide2.xml'))
        group = root.xpath("//p:grpSp[p:nvGrpSpPr/p:cNvPr[@name='Template group: footer-test']]", namespaces=NS)[0]
        actions = group.xpath('.//a:hlinkClick/@action', namespaces=NS)
        self.assertEqual({action.split('=', 1)[1] for action in actions
                          if action.startswith('ppaction://macro?name=')}, set(MACROS.values()))

    def test_page_count_mismatch_keeps_previous_output(self):
        self.fixture(pdf_pages=1)
        self.output.write_bytes(b'previous reviewed output')
        with self.assertRaises(ValueError):
            self.export()
        self.assertEqual(self.output.read_bytes(), b'previous reviewed output')

    def test_output_cannot_overwrite_input_presentation(self):
        self.fixture()
        original = self.pptx.read_bytes()
        self.output = self.pptx
        with self.assertRaises(ValueError):
            self.export()
        self.assertEqual(self.pptx.read_bytes(), original)

    def test_existing_macro_payload_is_not_silently_replaced(self):
        self.fixture()
        with ZipFile(self.pptx, 'a', compression=ZIP_DEFLATED) as package:
            package.writestr('ppt/vbaProject.bin', b'existing user macro')
        original = self.pptx.read_bytes()
        with self.assertRaises(ValueError):
            self.export()
        self.assertEqual(self.pptx.read_bytes(), original)
        self.assertFalse(self.output.exists())

    def test_failed_atomic_replace_preserves_existing_output(self):
        self.fixture()
        self.output.write_bytes(b'previous reviewed output')
        with patch.object(interactive.os, 'replace', side_effect=OSError('write failed')), \
                self.assertRaises(OSError):
            self.export()
        self.assertEqual(self.output.read_bytes(), b'previous reviewed output')
        self.assertEqual(list(self.root.glob('.slides.interactive*.pptm')), [])

    def test_vba_generation_failure_preserves_existing_output(self):
        self.fixture()
        self.output.write_bytes(b'previous reviewed output')
        with patch.object(interactive, 'build_vba_project', side_effect=ValueError('bad module')), \
                self.assertRaises(ValueError):
            interactive.export_interactive(self.pptx, self.pdf, self.output)
        self.assertEqual(self.output.read_bytes(), b'previous reviewed output')


if __name__ == '__main__':
    unittest.main()
