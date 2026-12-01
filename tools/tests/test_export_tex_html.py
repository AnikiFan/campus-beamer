# SPDX-License-Identifier: GPL-3.0-or-later
from pathlib import Path
import sys
import unittest

from lxml import etree
import pymupdf

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from export_tex_html import HREF, html_actions, page_svg, selectable_text


class TeXHTMLTests(unittest.TestCase):
    def test_vector_ids_and_unicode_text_are_independent_across_pages(self):
        with pymupdf.open() as pdf:
            for _ in range(2):
                pdf.new_page(width=400,height=300).insert_text((40,90),'Campus')
            shared = {}
            pages = [etree.fromstring(page_svg(page, shared).encode()) for page in pdf]
            self.assertTrue(shared)
            ids = [n.get('id') for root in pages for n in root.xpath('//*[@id]')]
            self.assertEqual(len(ids),len(set(ids)))
            for root in pages:
                for node in root.iter():
                    ref = node.get(HREF,'')
                    if ref.startswith('#'):
                        self.assertIn(ref[1:], set(shared.values()) | set(ids))
            self.assertIn('Campus',''.join(selectable_text(pdf[0])))

    def test_same_deck_jump_and_only_safe_external_links(self):
        with pymupdf.open() as pdf:
            pdf.new_page()
            pdf.new_page()
            page = pdf[0]
            bounds = pymupdf.Rect(0,0,60,20)
            page.insert_link(dict(kind=pymupdf.LINK_GOTO, page=1, to=pymupdf.Point(0,0), **{'from':bounds}))
            for uri in ('https://example.org','javascript:alert(1)'):
                page.insert_link(dict(kind=pymupdf.LINK_URI,uri=uri,**{'from':bounds}))
            page = pdf.reload_page(page)
            result = ''.join(html_actions(page, {}, Path('build/test.pdf')))
            self.assertIn('#slide-2',result)
            self.assertIn('https://example.org',result)
            self.assertNotIn('javascript:',result)
