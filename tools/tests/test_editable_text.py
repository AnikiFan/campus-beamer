# Copyright (C) 2026 Xiao Fan <xiaofan140@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later
"""Real PDF/PPTX tests for selective removal and native text reconstruction."""
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import pymupdf
from pptx import Presentation

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from editable_text import prepare_text, resolve_font, text_lines, line_text
from images_to_ppt import convert_pdf_to_pptx
import export_presentation


class EditableTextTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.pdf = self.root / 'input.pdf'
        self.pptx = self.root / 'output.pptx'

    def fixture(self):
        font = resolve_font('Carlito')
        if font is None:
            self.skipTest('Carlito and fontconfig are needed for rendered font tests')
        with pymupdf.open() as doc:
            page = doc.new_page(width=400, height=225)
            page.draw_rect(page.rect, color=None, fill=(.2, .3, .4))
            page.insert_font(fontname='Body', fontfile=font['path'])
            page.insert_text((20, 50), 'Editable text 123', fontname='Body', fontsize=18,
                             color=(1, 1, 1))
            # A formula in an unsupported math font remains in the background.
            page.insert_text((20, 100), 'a + b = c', fontname='symb', fontsize=18)
            page.insert_link({'kind': pymupdf.LINK_URI, 'from': pymupdf.Rect(20, 30, 160, 55),
                              'uri': 'https://example.org'})
            doc.save(self.pdf)

    def test_native_text_style_notes_links_and_source_preserved(self):
        self.fixture()
        before = self.pdf.read_bytes()
        notes = self.root / 'notes.json'
        notes.write_text(json.dumps(['Speaker note']))
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            result = convert_pdf_to_pptx(self.pdf, self.pptx, dpi=72,
                editable_text=True, strict_links=True, notes_path=notes)
        self.assertEqual(self.pdf.read_bytes(), before)
        self.assertEqual(result.external, 1)
        prs = Presentation(self.pptx)
        texts = [s for s in prs.slides[0].shapes if s.name.startswith('Editable text:')]
        self.assertEqual([s.text for s in texts], ['Editable text 123'])
        run = texts[0].text_frame.paragraphs[0].runs[0]
        self.assertEqual(run.font.name, 'Carlito')
        self.assertEqual(str(run.font.color.rgb), 'FFFFFF')
        self.assertAlmostEqual(run.font.size.pt, 18 * prs.slide_width / 400 / 12700, places=2)
        self.assertIn('Speaker note', prs.slides[0].notes_slide.notes_text_frame.text)
        report = json.loads(self.pptx.with_suffix('.text-report.json').read_text())
        self.assertEqual(report['pages'][0]['editable_lines'], 1)
        self.assertTrue(report['pages'][0]['retained'])

    def test_removal_keeps_background_and_formula(self):
        self.fixture()
        with pymupdf.open(self.pdf) as doc:
            original = doc[0].get_pixmap()
            clean, lines, _ = prepare_text(doc[0])
            try:
                self.assertEqual([line_text(l) for l in lines], ['Editable text 123'])
                self.assertNotIn('Editable', clean[0].get_text())
                self.assertIn('a', clean[0].get_text())
                rendered = clean[0].get_pixmap()
                self.assertEqual(original.pixel(10, 10), rendered.pixel(10, 10))
                # Formula region remains pixel-for-pixel identical.
                clip = pymupdf.Rect(0, 70, 200, 115)
                self.assertEqual(doc[0].get_pixmap(clip=clip).samples,
                                 clean[0].get_pixmap(clip=clip).samples)
            finally:
                clean.close()

    def test_unknown_font_and_rotation_remain_images(self):
        self.fixture()
        with pymupdf.open(self.pdf) as doc:
            with patch('editable_text.resolve_font', return_value=None):
                clean, lines, report = prepare_text(doc[0])
                self.assertEqual(lines, [])
                self.assertIn('Editable', clean[0].get_text())
                clean.close()
            doc[0].set_rotation(90)
            clean, lines, report = prepare_text(doc[0])
            self.assertEqual(lines, [])
            self.assertTrue(all('rotated' in r['reason'] for r in report['retained']))
            clean.close()

    def test_default_mode_has_no_native_text(self):
        self.fixture()
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            convert_pdf_to_pptx(self.pdf, self.pptx, dpi=72, auto_notes=False)
        self.assertFalse(any(s.name.startswith('Editable text:')
                             for s in Presentation(self.pptx).slides[0].shapes))
        self.assertFalse(self.pptx.with_suffix('.text-report.json').exists())

    def test_symbol_bullet_does_not_flatten_linked_toc_label(self):
        font = resolve_font('Carlito')
        if font is None:
            self.skipTest('Carlito is needed')
        with pymupdf.open() as doc:
            page = doc.new_page(width=400, height=225)
            page.insert_font(fontname='Body', fontfile=font['path'])
            page.insert_text((20, 50), '•', fontname='symb', fontsize=18)
            xref = page.get_contents()[-1]
            doc.update_stream(xref, b'/Span <</ActualText <FEFF25B6>>> BDC '
                              + doc.xref_stream(xref) + b' EMC')
            page.insert_text((35, 50), 'Introduction', fontname='Body', fontsize=18)
            self.assertEqual(len(text_lines(page)), 1)
            clean, lines, report = prepare_text(page)
            self.assertEqual([line_text(l).strip() for l in lines], ['Introduction'])
            self.assertEqual([r['text'] for r in report['retained']], ['▶'])
            self.assertNotIn('Introduction', clean[0].get_text())
            self.assertEqual(page.get_pixmap(clip=pymupdf.Rect(15, 25, 32, 55)).samples,
                             clean[0].get_pixmap(clip=pymupdf.Rect(15, 25, 32, 55)).samples)
            clean.close()
            doc.new_page(width=400, height=225)
            page = doc[0]
            page.insert_link({'kind': pymupdf.LINK_GOTO,
                              'from': page.search_for('Introduction')[0], 'page': 1})
            doc.save(self.pdf)
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            convert_pdf_to_pptx(self.pdf, self.pptx, dpi=72, editable_text=True, auto_notes=False)
        deck = Presentation(self.pptx)
        label = deck.slides[0].shapes[1]
        self.assertEqual(label.text, 'Introduction')
        self.assertIs(label.click_action.target_slide, deck.slides[1])

    def test_partial_text_link_is_a_run_in_the_same_textbox(self):
        self.fixture()
        with pymupdf.open(self.pdf) as doc:
            page = doc[0]
            for link in page.get_links():
                page.delete_link(link)
            rect = page.search_for('text')[0]
            page.insert_link({'kind': pymupdf.LINK_URI, 'from': rect,
                              'uri': 'https://example.org/native'})
            doc.saveIncr()
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            result = convert_pdf_to_pptx(self.pdf, self.pptx, dpi=72,
                                         editable_text=True, auto_notes=False, strict_links=True)
        slide = Presentation(self.pptx).slides[0]
        self.assertEqual(len(slide.shapes), 2)  # background plus one native textbox
        shape = slide.shapes[1]
        self.assertEqual(shape.text, 'Editable text 123')
        runs = shape.text_frame.paragraphs[0].runs
        groups = []
        for run in runs:
            address = run.hyperlink.address
            if groups and groups[-1][1] == address:
                groups[-1] = (groups[-1][0] + run.text, address)
            else:
                groups.append((run.text, address))
        self.assertEqual(groups,
                         [('Editable ', None), ('text', 'https://example.org/native'), (' 123', None)])
        self.assertEqual(result.external, 1)
        linked = [run for run in runs if run.hyperlink.address]
        for run in linked:
            color = run._r.rPr.hlinkClick.find(
                './/{http://schemas.microsoft.com/office/drawing/2018/hyperlinkcolor}hlinkClr')
            self.assertEqual(color.get('val'), 'tx')
            self.assertEqual(str(run.font.color.rgb), 'FFFFFF')
        linked[0].text = 'changed'
        self.assertEqual(linked[0].hyperlink.address, 'https://example.org/native')

    def test_native_text_internal_link_targets_slide_part(self):
        self.fixture()
        with pymupdf.open(self.pdf) as doc:
            doc.new_page(width=400, height=225)
            page = doc[0]
            for link in page.get_links():
                page.delete_link(link)
            page.insert_link({'kind': pymupdf.LINK_GOTO,
                              'from': page.search_for('Editable text 123')[0], 'page': 1})
            doc.saveIncr()
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            result = convert_pdf_to_pptx(self.pdf, self.pptx, dpi=72,
                                         editable_text=True, auto_notes=False, strict_links=True)
        prs = Presentation(self.pptx)
        slide = prs.slides[0]
        self.assertEqual(len(slide.shapes), 2)
        shape = slide.shapes[1]
        self.assertIs(shape.click_action.target_slide, prs.slides[1])
        self.assertIsNone(shape.text_frame.paragraphs[0].runs[0]._r.rPr.hlinkClick)
        self.assertEqual(result.internal, 1)

    def test_actualtext_zero_width_digits_do_not_flatten_cover(self):
        font = resolve_font('Carlito')
        if font is None:
            self.skipTest('Carlito is needed')
        with pymupdf.open() as doc:
            page = doc.new_page(width=400, height=225)
            page.insert_font(fontname='Body', fontfile=font['path'])
            page.insert_text((20, 40), 'Cover title', fontname='Body', fontsize=24)
            page.insert_text((20, 80), 'x123a', fontname='Body', fontsize=18)
            # Carlito old-style digits have no Unicode cmap entries. XeTeX
            # wraps such runs in ActualText, which MuPDF can extract with
            # zero-width glyph boxes and a spurious synthetic space.
            xref = page.get_contents()[-1]
            data = doc.xref_stream(xref).replace(b'019001910192', b'017401750176')
            doc.update_stream(xref, b'/Span <</ActualText (x123a)>> BDC ' + data + b' EMC')
            clean, lines, report = prepare_text(page)
            self.assertEqual([line_text(l) for l in lines], ['Cover title', 'x123a'])
            self.assertEqual(report['retained'], [])
            self.assertFalse(clean[0].get_text().strip())
            clean.close()
            doc.save(self.pdf)
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            convert_pdf_to_pptx(self.pdf, self.pptx, dpi=72, editable_text=True, auto_notes=False)
        self.assertEqual(''.join(s.text for s in Presentation(self.pptx).slides[0].shapes
                                 if s.name.startswith('Editable text:')), 'Cover titlex123a')

    def test_actualtext_ligature_is_editable_without_extreme_tracking(self):
        font = resolve_font('Carlito')
        if font is None:
            self.skipTest('Carlito is needed')
        with pymupdf.open() as doc:
            page = doc.new_page(width=400, height=225)
            page.insert_font(fontname='Body', fontfile=font['path'])
            page.insert_text((20, 50), 'ﬁ', fontname='Body', fontsize=18)
            xref = page.get_contents()[-1]
            doc.update_stream(xref, b'/Span <</ActualText (fi)>> BDC '
                              + doc.xref_stream(xref) + b' EMC')
            doc.save(self.pdf)
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            convert_pdf_to_pptx(self.pdf, self.pptx, dpi=72,
                                editable_text=True, auto_notes=False)
        shapes = [s for s in Presentation(self.pptx).slides[0].shapes
                  if s.name.startswith('Editable text:')]
        self.assertEqual(len(shapes), 1)
        self.assertEqual(shapes[0].text, 'fi')
        # ActualText exposes a glyph cluster, not independent glyph advances:
        # a zero-width suffix must not create a full-letter tracking jump.
        runs = shapes[0].text_frame.paragraphs[0].runs
        self.assertTrue(all(abs(int(r._r.rPr.get('spc', '0'))) < 100 for r in runs))

    def test_footer_ink_is_centered_in_its_band(self):
        font = resolve_font('Carlito')
        if font is None:
            self.skipTest('Carlito is needed')
        with pymupdf.open() as doc:
            page = doc.new_page(width=400, height=225)
            page.draw_rect(pymupdf.Rect(0, 213, 400, 225), color=None, fill=(0, 0, 0))
            page.insert_font(fontname='Body', fontfile=font['path'])
            page.insert_text((20, 220), '1/20', fontname='Body', fontsize=8, color=(1, 1, 1))
            doc.save(self.pdf)
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            convert_pdf_to_pptx(self.pdf, self.pptx, dpi=72, editable_text=True, auto_notes=False)
        shape = Presentation(self.pptx).slides[0].shapes[1]
        run = shape.text_frame.paragraphs[0].runs[0]
        # Independently render the native font at the exported baseline.
        with pymupdf.open() as doc:
            page = doc.new_page(width=400, height=225)
            page.insert_font(fontname='Body', fontfile=font['path'])
            page.insert_text((shape.left/12700, shape.top/12700+run.font.size.pt),
                             shape.text, fontname='Body', fontsize=run.font.size.pt)
            box = page.get_bboxlog()[0][1]
            self.assertAlmostEqual((box[1]+box[3])/2, 219, places=3)

    def test_whole_text_link_uses_textbox_action_without_link_style(self):
        self.fixture()
        with pymupdf.open(self.pdf) as doc:
            page = doc[0]
            for link in page.get_links():
                page.delete_link(link)
            page.insert_link({'kind': pymupdf.LINK_URI,
                              'from': page.search_for('Editable text 123')[0],
                              'uri': 'https://example.org/native'})
            doc.saveIncr()
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            convert_pdf_to_pptx(self.pdf, self.pptx, dpi=72, editable_text=True, auto_notes=False)
        slide = Presentation(self.pptx).slides[0]
        self.assertEqual(len(slide.shapes), 2)
        shape = slide.shapes[1]
        self.assertEqual(shape.click_action.hyperlink.address, 'https://example.org/native')
        run = shape.text_frame.paragraphs[0].runs[0]
        self.assertIsNone(run._r.rPr.hlinkClick)
        self.assertEqual(str(run.font.color.rgb), 'FFFFFF')
        self.assertFalse(run.font.underline)

    def test_cjk_text_and_bold_font_are_native(self):
        chinese, bold = resolve_font('FandolHei-Regular'), resolve_font('Carlito-Bold')
        if chinese is None or bold is None:
            self.skipTest('TeX CJK fonts and Carlito are needed')
        with pymupdf.open() as doc:
            page = doc.new_page(width=400, height=225)
            page.insert_font(fontname='Chinese', fontfile=chinese['path'])
            page.insert_font(fontname='Bold', fontfile=bold['path'])
            page.insert_text((20, 50), '中文正文', fontname='Chinese', fontsize=18, color=(1, 0, 0))
            page.insert_text((20, 100), 'Bold text', fontname='Bold', fontsize=18)
            doc.save(self.pdf)
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            convert_pdf_to_pptx(self.pdf, self.pptx, dpi=72, editable_text=True, auto_notes=False)
        shapes = [s for s in Presentation(self.pptx).slides[0].shapes
                  if s.name.startswith('Editable text:')]
        self.assertEqual([s.text for s in shapes], ['中文正文', 'Bold text'])
        cjk = shapes[0].text_frame.paragraphs[0].runs[0]
        self.assertIn('typeface="FandolHei"', cjk._r.xml)
        self.assertEqual(str(cjk.font.color.rgb), 'FF0000')
        self.assertTrue(shapes[1].text_frame.paragraphs[0].runs[0].font.bold)

    def mixed_fixture(self, *, footer=False):
        fonts = {name: resolve_font(name) for name in
                 ('FandolHei-Regular', 'Carlito-Bold', 'Carlito')}
        if not all(fonts.values()):
            self.skipTest('TeX CJK fonts and Carlito are needed')
        size = 8 if footer else 18
        pieces = [('中文', 'FandolHei-Regular', size, (1, 0, 0)),
                  ('Model', 'Carlito-Bold', size, (0, 0, 1)),
                  ('2026', 'Carlito', size if footer else 14, (0, .5, 0)),
                  ('结果', 'FandolHei-Regular', size, (1, 0, 0))]
        with pymupdf.open() as doc:
            page = doc.new_page(width=400, height=225)
            if footer:
                page.draw_rect(pymupdf.Rect(0, 213, 400, 225), color=None, fill=(0, 0, 0))
            for i, (name, font) in enumerate(fonts.items()):
                page.insert_font(fontname=f'Font{i}', fontfile=font['path'])
            x, baseline = 20, 220 if footer else 50
            for text, name, point_size, color in pieces:
                page.insert_text((x, baseline), text, fontname=f'Font{list(fonts).index(name)}',
                                 fontsize=point_size, color=color)
                x += fonts[name]['font'].text_length(text, fontsize=point_size)
            doc.save(self.pdf)
        return fonts, pieces

    def test_mixed_fonts_digits_sizes_and_colors_share_one_textbox(self):
        fonts, pieces = self.mixed_fixture()
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            convert_pdf_to_pptx(self.pdf, self.pptx, dpi=72,
                                editable_text=True, auto_notes=False)
        deck = Presentation(self.pptx)
        shapes = [s for s in deck.slides[0].shapes if s.name.startswith('Editable text:')]
        self.assertEqual(len(shapes), 1)
        self.assertEqual(shapes[0].text, '中文Model2026结果')
        runs = shapes[0].text_frame.paragraphs[0].runs
        offset = 0
        for text, name, size, color in pieces:
            end = offset + len(text)
            cursor = 0
            for run in runs:
                run_end = cursor + len(run.text)
                if cursor < end and run_end > offset:
                    self.assertEqual(run.font.name, fonts[name]['family'])
                    self.assertAlmostEqual(run.font.size.pt, size * deck.slide_width / 400 / 12700,
                                           places=2)
                    self.assertEqual(bool(run.font.bold), name == 'Carlito-Bold')
                    self.assertEqual(str(run.font.color.rgb),
                                     {'中文': 'FF0000', 'Model': '0000FF',
                                      '2026': '008000', '结果': 'FF0000'}[text])
                cursor = run_end
            offset = end

    def test_adjacent_same_baseline_pdf_fragments_merge_in_reading_order(self):
        font = resolve_font('Carlito')
        if font is None:
            self.skipTest('Carlito is needed')
        with pymupdf.open() as doc:
            page = doc.new_page(width=400, height=225)
            page.insert_font(fontname='Body', fontfile=font['path'])
            suffix_x = 20 + font['font'].text_length('Model ', fontsize=18)
            # Different paint order makes these separate PDF lines even though
            # they form one continuous visual line.
            page.insert_text((suffix_x, 50), '2026', fontname='Body', fontsize=18)
            page.insert_text((20, 50), 'Model ', fontname='Body', fontsize=18)
            doc.save(self.pdf)
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            convert_pdf_to_pptx(self.pdf, self.pptx, dpi=72,
                                editable_text=True, auto_notes=False)
        texts = [s.text for s in Presentation(self.pptx).slides[0].shapes
                 if s.name.startswith('Editable text:')]
        self.assertEqual(texts, ['Model 2026'])

    def test_unavailable_whitespace_font_does_not_break_mixed_line(self):
        font = resolve_font('Carlito')
        if font is None:
            self.skipTest('Carlito is needed')
        with pymupdf.open() as doc:
            page = doc.new_page(width=400, height=225)
            page.insert_font(fontname='Body', fontfile=font['path'])
            x = 20
            page.insert_text((x, 50), 'Alpha', fontname='Body', fontsize=18)
            x += font['font'].text_length('Alpha', fontsize=18)
            page.insert_text((x, 50), ' ', fontname='helv', fontsize=18)
            x += pymupdf.Font('helv').text_length(' ', fontsize=18)
            page.insert_text((x, 50), 'Beta', fontname='Body', fontsize=18)
            doc.save(self.pdf)
        # A space needs its PDF advance, but not an installed copy of the
        # otherwise unused font. Nonblank unsupported text still falls back.
        original_resolver = resolve_font
        with patch('editable_text.resolve_font', side_effect=lambda name:
                   None if name == 'Helvetica' else original_resolver(name)):
            with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
                convert_pdf_to_pptx(self.pdf, self.pptx, dpi=72,
                                    editable_text=True, auto_notes=False)
        shapes = [s for s in Presentation(self.pptx).slides[0].shapes
                  if s.name.startswith('Editable text:')]
        self.assertEqual([shape.text for shape in shapes], ['Alpha Beta'])

    def test_separate_columns_on_same_baseline_remain_separate(self):
        font = resolve_font('Carlito')
        if font is None:
            self.skipTest('Carlito is needed')
        with pymupdf.open() as doc:
            page = doc.new_page(width=400, height=225)
            page.insert_font(fontname='Body', fontfile=font['path'])
            page.insert_text((20, 50), 'Left 123', fontname='Body', fontsize=18)
            page.insert_text((250, 50), 'Right 456', fontname='Body', fontsize=18)
            doc.save(self.pdf)
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            convert_pdf_to_pptx(self.pdf, self.pptx, dpi=72,
                                editable_text=True, auto_notes=False)
        shapes = [s for s in Presentation(self.pptx).slides[0].shapes
                  if s.name.startswith('Editable text:')]
        self.assertEqual([s.text for s in shapes], ['Left 123', 'Right 456'])
        self.assertAlmostEqual(shapes[0].left / 12700, 20, places=2)
        self.assertAlmostEqual(shapes[1].left / 12700, 250, places=2)

    def test_mixed_font_whole_and_partial_links_keep_one_textbox(self):
        for whole in (True, False):
            with self.subTest(whole=whole):
                self.mixed_fixture()
                with pymupdf.open(self.pdf) as doc:
                    page = doc[0]
                    rect = pymupdf.Rect()
                    for text in (('中文', 'Model', '2026', '结果') if whole else ('Model', '2026')):
                        for match in page.search_for(text):
                            rect |= match
                    page.insert_link({'kind': pymupdf.LINK_URI, 'from': rect,
                                      'uri': 'https://example.org/mixed'})
                    doc.saveIncr()
                with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
                    result = convert_pdf_to_pptx(self.pdf, self.pptx, dpi=72,
                                                editable_text=True, auto_notes=False,
                                                strict_links=True)
                slide = Presentation(self.pptx).slides[0]
                shapes = [s for s in slide.shapes if s.name.startswith('Editable text:')]
                self.assertEqual(len(shapes), 1)
                shape = shapes[0]
                self.assertEqual(shape.text, '中文Model2026结果')
                self.assertEqual(result.external, 1)
                runs = shape.text_frame.paragraphs[0].runs
                if whole:
                    self.assertEqual(shape.click_action.hyperlink.address, 'https://example.org/mixed')
                    self.assertTrue(all(r._r.rPr.hlinkClick is None for r in runs))
                else:
                    linked = [r for r in runs if r.hyperlink.address]
                    self.assertEqual(''.join(r.text for r in linked), 'Model2026')
                    self.assertTrue(all(r.hyperlink.address == 'https://example.org/mixed' for r in linked))
                    self.assertTrue(all(not r.font.underline for r in linked))

    def test_mixed_font_footer_uses_shared_baseline_and_combined_ink_center(self):
        fonts, pieces = self.mixed_fixture(footer=True)
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            convert_pdf_to_pptx(self.pdf, self.pptx, dpi=72,
                                editable_text=True, auto_notes=False)
        shapes = [s for s in Presentation(self.pptx).slides[0].shapes
                  if s.name.startswith('Editable text:')]
        self.assertEqual(len(shapes), 1)
        shape = shapes[0]
        paragraph = shape.text_frame.paragraphs[0]
        self.assertEqual(paragraph._p.pPr.get('fontAlgn'), 'base')
        baseline = shape.top / 12700 + max(run.font.size.pt for run in paragraph.runs)
        with pymupdf.open() as doc:
            page = doc.new_page(width=400, height=225)
            x = 20
            for i, (text, name, size, _) in enumerate(pieces):
                page.insert_font(fontname=f'Font{i}', fontfile=fonts[name]['path'])
                page.insert_text((x, baseline), text, fontname=f'Font{i}', fontsize=size)
                x += fonts[name]['font'].text_length(text, fontsize=size)
            boxes = [box for kind, box in page.get_bboxlog() if kind == 'fill-text']
            self.assertAlmostEqual((min(b[1] for b in boxes) + max(b[3] for b in boxes)) / 2,
                                   219, places=3)

    def test_later_covering_artwork_keeps_text_in_background(self):
        self.fixture()
        with pymupdf.open(self.pdf) as doc:
            doc[0].draw_rect(pymupdf.Rect(20, 35, 160, 55), fill=(1, 0, 0))
            clean, lines, report = prepare_text(doc[0])
            self.assertEqual(lines, [])
            self.assertIn('overlapping later artwork', [r['reason'] for r in report['retained']])
            self.assertEqual(clean[0].get_pixmap().samples, doc[0].get_pixmap().samples)
            clean.close()

    def test_inflated_stroke_bounds_do_not_flatten_uncovered_text(self):
        for y, editable in ((58, True), (43, False)):
            with self.subTest(stroke_y=y):
                self.fixture()
                with pymupdf.open(self.pdf) as doc:
                    page = doc[0]
                    page.draw_line((20, y), (160, y), color=(1, 0, 0), width=.5)
                    clean, lines, report = prepare_text(page)
                    self.assertEqual('Editable text 123' in [line_text(l) for l in lines], editable)
                    clean.close()

    def test_footer_separator_does_not_flatten_author_and_title(self):
        font = resolve_font('Carlito')
        if font is None:
            self.skipTest('Carlito is needed')
        with pymupdf.open() as doc:
            page = doc.new_page(width=400, height=225)
            page.insert_font(fontname='Body', fontfile=font['path'])
            page.insert_text((20, 222), 'Author', fontname='Body', fontsize=8)
            page.insert_text((44, 222), '|', fontname='symb', fontsize=8)
            page.insert_text((49, 222), 'Title', fontname='Body', fontsize=8)
            clean, lines, report = prepare_text(page)
            self.assertEqual(''.join(line_text(l).strip() for l in lines), 'AuthorTitle')
            self.assertEqual(clean[0].get_text().strip(), '|')
            clean.close()

    def test_editable_variant_enables_actualtext_without_changing_source(self):
        source = Path('examples/example.tex')
        writes = []
        with patch.object(Path, 'write_text', lambda path, text: writes.append((path, text))), \
                patch.object(export_presentation.subprocess, 'run'):
            output = export_presentation.render_variant(source, 'editable', 'latexmk')
        self.assertEqual(output, Path('build/example.editable-slides.pdf'))
        self.assertIn('\\XeTeXgenerateactualtext=1', writes[0][1])
        self.assertIn('\\def\\campusnotesmode{slides}', writes[0][1])
        self.assertNotEqual(writes[0][0], source)


if __name__ == '__main__':
    unittest.main()
