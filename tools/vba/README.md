# PowerPoint navigation macros

These original GPL-3.0-or-later sources implement the optional interactive
presentation. See the [user guide](../../docs/usage.md#交互宏版与多版本导出实验性)
for export commands, activation and platform limits.

- `CampusNavigation.bas`: recursive slide-text search, stable SlideID history,
  footer callbacks for search, history, slide overview and full-screen presentation, plus an explicit start/enable entry point.
- `CampusEvents.cls`: PowerPoint Application events used to observe navigation.
- `../vba_project.py`: builds a source-only VBA project from these two files.
  It uses the MIT-licensed [pyOpenVBA](https://github.com/WilliamSmithEdward/pyOpenVBA)
  low-level CFB writer and compression routines. It does not use that package's
  Office-authored templates, nor bundle a third-party `vbaProject.bin`.

The generated compound file follows [MS-OVBA](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-ovba/575462ba-bf67-4190-9fac-c275523c75fc)
and [MS-CFB](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-cfb/).
Version `0xFFFF` and omitted performance caches select the interoperable source
representation; the target Office application must compile it. Sources remain
reviewable `.bas`/`.cls` files. Keep their prompts ASCII/code-page 1252 (use
`ChrW` for additional UI characters); input and searched slide text are Unicode.

The callbacks only inspect presentation content, navigate slides and display
search dialogs. They do not access files, network, processes or trust settings.
No `Auto_Open` activation is assumed. Start history with the first-slide emblem
or the `CampusStart` macro; a first footer click initializes from the current
slide, so it cannot recover earlier visits.

## Maintainer checks

Run `make test`, `make dist`, and `make pptx-variants MAIN=examples/example`.
Inspect the `.interactive.report.json` and round-trip the embedded source with
an independent MS-OVBA reader. Check matching page counts, notes, ordinary
links, and the macro hit areas in both 16:9 and 4:3. Package verification is
not proof that VBA compiled or ran in PowerPoint.

Before promoting this feature from experimental, test on Windows desktop
PowerPoint with macros allowed: initialize from the cover; use both keyboard
and ordinary hyperlinks; navigate 1 → 4 → 2; go back to 4, then 1, and forward
again; branch to a different page and check that the old forward branch is
removed. Search Chinese/English text inside a box group, repeat to cycle,
cancel the dialog, and test a missing keyword. End/restart the show and verify
that history resets. Open the overview, pick a distant slide and check that history can take you back. From a windowed show, click the full-screen control and verify that the new show opens on the same slide and restores the presentation’s configured show type. Confirm all three deliverables still open independently.

Native PowerPoint execution has not yet been verified in the Linux development
environment. Do not change this status based only on successful ZIP/CFB parsing
or LibreOffice rendering.
