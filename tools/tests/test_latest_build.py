# Part of Campus Beamer. See LICENSE for the GNU GPL v3 notice.
"""Check ownership and invalidation of private exports across revisions."""
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from latest_build import record, STATE


class LatestBuildTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(temp.name)
        self.entry = Path('talk.tex')
        self.entry.write_text('title')
        self.body = Path('body.tex')
        self.body.write_text('v1')
        self.preview = Path('build/draft/main/page-0001.png')
        self.preview.parent.mkdir(parents=True)
        self.preview.write_bytes(b'preview')
        Path('build/main.fls').write_text('INPUT talk.tex\nINPUT body.tex\nOUTPUT build/main.log\n')
        self.html = Path('build/main.html')
        self.html.write_text('v1')
        record('draft', self.entry)
        record('html', self.entry)

    def test_same_revision_keeps_variants_new_body_retires_them(self):
        record('pdf', self.entry)
        self.assertTrue(self.preview.exists())
        self.assertTrue(self.html.exists())
        self.body.write_text('v2')
        record('pdf', self.entry)
        self.assertFalse(self.preview.exists())
        self.assertFalse(self.html.exists())

    def test_only_unmodified_owned_paths_are_removed(self):
        keep = [self.html, Path('build/outline-normalized.md'), Path('build/manual.pdf'),
                Path('build/draft/main/extra.png'), Path('build/talk.notes.json'),
                Path('build/main.pptx'), Path('private.txt')]
        for path in keep:
            path.write_text('manual')
        state = json.loads(STATE.read_text())
        state['files']['build/../private.txt'] = sha256(b'manual').hexdigest()
        STATE.write_text(json.dumps(state))
        self.entry.write_text('new title')
        record('pdf', self.entry)
        self.assertFalse(self.preview.exists())
        for path in keep:
            self.assertEqual(path.read_text(), 'manual')

    def test_unreadable_manifest_cannot_establish_ownership(self):
        STATE.write_text('{')
        self.body.write_text('v2')
        record('pdf', self.entry)
        self.assertTrue(self.html.exists())
        self.assertTrue(self.preview.exists())
        self.assertEqual(json.loads(STATE.read_text())['files'], {})

    def test_symlink_is_not_a_build_product(self):
        self.preview.unlink()
        self.preview.symlink_to(self.body.absolute())
        self.body.write_text('preview')
        record('pdf', self.entry)
        self.assertTrue(self.preview.is_symlink())
        self.assertEqual(self.body.read_text(), 'preview')
