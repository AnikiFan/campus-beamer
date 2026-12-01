# Copyright (C) 2026 Xiao Fan <xiaofan140@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the navigation VBA project from reviewed, local text sources.

Only pyOpenVBA's CFB writer and MS-OVBA compression are used. Its host-file
factories use binary templates, so they deliberately are not used here.
The project contains no compiled code: MS-OVBA 2.3.4.1 and 2.4.1 require
Version=0xFFFF and omitted performance caches for an interoperable writer.
PowerPoint compiles these source streams when the user permits macros.

Format references:
https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-ovba/4d20e95c-0c17-47d6-84b9-8da95d8ea129
https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-ovba/43531f35-2801-4cac-b6da-88dc975056da
https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-cfb/
"""
from __future__ import annotations

from pathlib import Path
import struct
from uuid import NAMESPACE_URL, uuid5


_PROJECT_NAME = "CampusBeamer"
_PROJECT_ID = "{" + str(uuid5(NAMESPACE_URL, "https://github.com/AnikiFan/campus-beamer/vba")).upper() + "}"
_MODULES = (("CampusNavigation", False), ("CampusEvents", True))
_CLASS_BASE = '0{FCFB3D2A-A0FA-1068-A738-08002B3371B5}'

# PowerPoint supplies the intrinsic VBA and PowerPoint object libraries when
# loading its project, including the early-bound types used by WithEvents.
# Like a native PowerPoint dir stream, only additional references go here.
# https://learn.microsoft.com/en-us/office/vba/language/reference/user-interface-help/can-t-find-project-or-library
# Type libraries resolve by GUID/version in the Office installation. Paths are
# registration hints, not files read or bundled by this exporter.
_REFERENCES = (
    ("stdole", "00020430-0000-0000-C000-000000000046", "2.0",
     r"C:\Windows\System32\stdole2.tlb", "OLE Automation"),
    ("Office", "2DF8D04C-5BFA-101B-BDE5-00AA0044DE52", "2.8",
     r"C:\Program Files\Common Files\Microsoft Shared\OFFICE16\MSO.DLL",
     "Microsoft Office 16.0 Object Library"),
)


def _record(identifier: int, data: bytes = b"") -> bytes:
    return struct.pack("<HI", identifier, len(data)) + data


def _u32_record(identifier: int, value: int) -> bytes:
    return _record(identifier, struct.pack("<I", value))


def _dual_string(identifier: int, reserved: int, text: str = "") -> bytes:
    return (_record(identifier, text.encode("cp1252"))
            + _record(reserved, text.encode("utf-16-le")))


def _empty_compound_file() -> bytes:
    """Create a CFB v3 container with only its root, FAT and directory.

    Every byte is generated from MS-CFB header/directory constants. There is
    no Office-authored template or pre-existing VBA binary in this seed.
    """
    free, end, fat = 0xFFFFFFFF, 0xFFFFFFFE, 0xFFFFFFFD
    header = struct.pack(
        "<8s16sHHHHH6s9I109I",
        bytes.fromhex("D0CF11E0A1B11AE1"), bytes(16),
        0x003E, 3, 0xFFFE, 9, 6, bytes(6),
        0, 1, 1, 0, 4096, end, 0, end, 0,
        0, *([free] * 108),
    )
    root_name = "Root Entry\0".encode("utf-16-le")
    root = struct.pack(
        "<64sHBBIII16sIQQIQ", root_name, len(root_name), 5, 1,
        free, free, free, bytes(16), 0, 0, 0, end, 0,
    )
    return header + struct.pack("<128I", fat, end, *([free] * 126)) + root + bytes(384)


def _module_source(path: Path, name: str, is_class: bool) -> bytes:
    source = path.read_text(encoding="utf-8-sig")
    lines = source.splitlines()
    if is_class and lines and lines[0].startswith("VERSION "):
        # VERSION/BEGIN/END describe the exported .cls file, not VBA code.
        try:
            lines = lines[lines.index("END") + 1:]
        except ValueError as error:
            raise ValueError(f"Malformed class export header: {path}") from error
    expected_name = f'Attribute VB_Name = "{name}"'
    if not lines or lines[0] != expected_name:
        raise ValueError(f"{path} must start its module attributes with {expected_name}")
    if is_class and not any(line.startswith("Attribute VB_Base = ") for line in lines):
        # The exported .cls omits this attribute; the in-project class needs
        # it so that `New CampusEvents` creates a normal VBA class instance.
        lines.insert(1, f'Attribute VB_Base = "{_CLASS_BASE}"')
    source = "\r\n".join(lines) + "\r\n"
    try:
        return source.encode("cp1252")
    except UnicodeEncodeError as error:
        raise ValueError(f"{path} must use code-page-1252 VBA source; use ChrW for Unicode UI text") from error


def _directory_stream() -> bytes:
    """Uncompressed MS-OVBA dir records, with module text offsets of zero."""
    result = bytearray()
    result += _u32_record(0x0001, 1)  # Windows SYS_WIN32; no platform-specific compiled code.
    result += _u32_record(0x0002, 0x0409)
    result += _u32_record(0x0014, 0x0409)
    result += _record(0x0003, struct.pack("<H", 1252))
    result += _record(0x0004, _PROJECT_NAME.encode("ascii"))
    result += _dual_string(0x0005, 0x0040)
    result += _dual_string(0x0006, 0x003D)  # Both empty help-file paths.
    result += _u32_record(0x0007, 0)
    result += _u32_record(0x0008, 0)
    result += struct.pack("<HIIH", 0x0009, 4, 1, 0)  # PROJECTVERSION has a reserved size.
    result += _dual_string(0x000C, 0x003C)
    for name, guid, version, path, description in _REFERENCES:
        result += _dual_string(0x0016, 0x003E, name)
        libid = f"*\\G{{{guid}}}#{version}#0#{path}#{description}".encode("cp1252")
        result += _record(0x000D, struct.pack("<I", len(libid)) + libid + struct.pack("<IH", 0, 0))
    result += _record(0x000F, struct.pack("<H", len(_MODULES)))
    result += _record(0x0013, b"\xff\xff")
    for name, is_class in _MODULES:
        result += _dual_string(0x0019, 0x0047, name)
        result += _dual_string(0x001A, 0x0032, name)
        result += _dual_string(0x001C, 0x0048)
        result += _u32_record(0x0031, 0)
        result += _u32_record(0x001E, 0)
        result += _record(0x002C, b"\xff\xff")
        result += _record(0x0022 if is_class else 0x0021)
        result += _record(0x002B)
    result += _record(0x0010)
    return bytes(result)


def _protection_value(data: bytes) -> str:
    """Encode the required unlocked/visible PROJECT fields, MS-OVBA 2.4.3.

    This is the format's reversible obfuscation, not encryption/security.
    A constant zero seed makes the generated project reproducible.
    """
    key = sum(_PROJECT_ID.encode("ascii")) & 0xFF
    result = bytearray((0, 2, key))
    plain, encrypted_one, encrypted_two = key, key, 2
    for value in struct.pack("<I", len(data)) + data:
        encrypted = value ^ ((encrypted_two + plain) & 0xFF)
        result.append(encrypted)
        plain, encrypted_one, encrypted_two = value, encrypted, encrypted_one
    return result.hex().upper()


def _project_stream() -> bytes:
    lines = [f'ID="{_PROJECT_ID}"']
    lines.extend(f'{"Class" if is_class else "Module"}={name}' for name, is_class in _MODULES)
    lines.extend((
        f'Name="{_PROJECT_NAME}"', 'HelpContextID="0"',
        'VersionCompatible32="393222000"',
        f'CMG="{_protection_value(bytes(4))}"',
        f'DPB="{_protection_value(bytes(1))}"',
        f'GC="{_protection_value(bytes((255,)))}"',
        "", "[Host Extender Info]",
        "&H00000001={3832D640-CF90-11CF-8E43-00A0C911005A};VBE;&H00000000",
        "", "[Workspace]",
    ))
    lines.extend(f"{name}=0, 0, 0, 0, C" for name, _ in _MODULES)
    return ("\r\n".join(lines) + "\r\n").encode("cp1252")


def build_vba_project(source_dir: Path | None = None) -> bytes:
    """Return an original source-only vbaProject.bin for PowerPoint.

    Source names are deliberately fixed: an unrelated file in the source
    directory is never silently included in the generated presentation.
    """
    from pyopenvba.cfb import CFB
    from pyopenvba.vba import compress

    source_dir = Path(source_dir) if source_dir is not None else Path(__file__).resolve().parent / "vba"
    sources = {
        name: _module_source(source_dir / (name + (".cls" if is_class else ".bas")), name, is_class)
        for name, is_class in _MODULES
    }
    compound = CFB.from_bytes(_empty_compound_file())
    compound.add_substorage_at([], "VBA")
    compound.add_stream_at([], "PROJECT", _project_stream())
    compound.add_stream_at([], "PROJECTwm", b"".join(
        name.encode("cp1252") + b"\0" + name.encode("utf-16-le") + b"\0\0"
        for name, _ in _MODULES
    ) + b"\0\0")
    compound.add_stream_at(["VBA"], "_VBA_PROJECT", bytes.fromhex("CC61FFFF000100"))
    compound.add_stream_at(["VBA"], "dir", compress(_directory_stream()))
    for name, source in sources.items():
        compound.add_stream_at(["VBA"], name, compress(source))
    return compound.to_bytes()
