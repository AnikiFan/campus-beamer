# Copyright (C) 2026 Xiao Fan <xiaofan140@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later
"""Check generated original VBA source, references and source-only containers."""
from pathlib import Path
import random
import shutil
import string
import sys
import tempfile
import unittest

from pyopenvba.cfb import CFB
from pyopenvba.vba import decompress, parse_vba_project, VBAModuleKind

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from vba_project import build_vba_project


class VbaProjectTests(unittest.TestCase):
    source_dir = Path(__file__).resolve().parents[1] / "vba"

    def test_project_contains_only_reviewed_original_sources(self):
        blob = build_vba_project()
        self.assertEqual(blob, build_vba_project())
        compound = CFB.from_bytes(blob)
        self.assertEqual(set(compound.list_streams()), {
            "PROJECT", "PROJECTwm", "_VBA_PROJECT", "dir",
            "CampusNavigation", "CampusEvents",
        })
        project = parse_vba_project(compound)
        self.assertEqual(project.name, "CampusBeamer")
        self.assertEqual(project.code_page, 1252)
        self.assertFalse(project.protection.has_password)
        self.assertEqual(project.get_module("CampusNavigation").kind, VBAModuleKind.standard)
        self.assertEqual(project.get_module("CampusEvents").kind, VBAModuleKind.other)
        for name, extension in (("CampusNavigation", ".bas"), ("CampusEvents", ".cls")):
            expected = (self.source_dir / (name + extension)).read_text(encoding="utf-8")
            actual = project.get_module(name).source.replace("\r\n", "\n")
            if extension == ".cls":
                expected = expected[expected.index('Attribute VB_Name'):]
                actual = "\n".join(line for line in actual.split("\n")
                                   if not line.startswith("Attribute VB_Base = "))
            self.assertEqual(actual, expected.rstrip("\n") + "\n")

    def test_source_only_records_and_class_instantiation_metadata(self):
        compound = CFB.from_bytes(build_vba_project())
        self.assertEqual(compound.get_stream_in_storage("VBA", "_VBA_PROJECT"),
                         bytes.fromhex("CC61FFFF000100"))
        project = parse_vba_project(compound)
        self.assertEqual(project.project_cookie, 0xFFFF)
        for module in project.modules:
            self.assertEqual(module.text_offset, 0)
            self.assertEqual(module.cookie, 0xFFFF)
            self.assertEqual(module.prefix_bytes, b"")
            self.assertEqual(decompress(compound.get_stream_in_storage("VBA", module.name)),
                             module.source.encode("cp1252"))
        source = project.get_module("CampusEvents").source
        self.assertNotIn("VERSION 1.0 CLASS", source)
        self.assertIn('Attribute VB_Base = "0{FCFB3D2A-A0FA-1068-A738-08002B3371B5}"', source)
        self.assertIn("Public WithEvents App As PowerPoint.Application", source)
        references = {reference.name: reference.libid for reference in project.references}
        # VBA and the host's PowerPoint type library are supplied intrinsically;
        # writing registered duplicates diverges from native PowerPoint projects.
        self.assertEqual(set(references), {"stdole", "Office"})
        self.assertIn("{2DF8D04C-5BFA-101B-BDE5-00AA0044DE52}#2.8#0#", references["Office"])

    def test_large_module_survives_compression_and_regular_cfb_sectors(self):
        with tempfile.TemporaryDirectory() as temporary:
            source_dir = Path(temporary)
            shutil.copyfile(self.source_dir / "CampusEvents.cls", source_dir / "CampusEvents.cls")
            rng = random.Random(17)
            comments = ["' " + "".join(rng.choices(string.ascii_letters + string.digits, k=100))
                        for _ in range(400)]
            expected = '\n'.join(['Attribute VB_Name = "CampusNavigation"',
                                  'Option Explicit', *comments, ''])
            (source_dir / "CampusNavigation.bas").write_text(expected, encoding="utf-8")
            # Unrelated local source must never become an embedded macro.
            (source_dir / "Private.bas").write_text('Sub PrivateMacro()\nEnd Sub\n', encoding="utf-8")
            compound = CFB.from_bytes(build_vba_project(source_dir))
            self.assertGreater(len(compound.get_stream_in_storage("VBA", "CampusNavigation")), 4096)
            project = parse_vba_project(compound)
            self.assertEqual(project.get_module("CampusNavigation").source.replace("\r\n", "\n"), expected)
            self.assertNotIn("Private", compound.list_streams())

    def test_mismatched_module_name_and_unrepresentable_source_are_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            source_dir = Path(temporary)
            shutil.copyfile(self.source_dir / "CampusEvents.cls", source_dir / "CampusEvents.cls")
            target = source_dir / "CampusNavigation.bas"
            target.write_text('Attribute VB_Name = "AnotherModule"\n', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "module attributes"):
                build_vba_project(source_dir)
            target.write_text('Attribute VB_Name = "CampusNavigation"\n\' 中文\n', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "ChrW"):
                build_vba_project(source_dir)


if __name__ == "__main__":
    unittest.main()
