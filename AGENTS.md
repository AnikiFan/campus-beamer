# AGENTS.md

This repository is a reusable, institution-neutral Beamer harness. Keep the
demo stable and let an agent author private talks from a brief and local
materials. This file is the short router for repository work; read the linked
workflow guide only when the task needs it.

## Choose the smallest relevant guide

- **Create or revise a talk:** use
  [`campus-beamer-authoring`](.agents/skills/campus-beamer-authoring/SKILL.md).
  A request such as “根据大纲制作 PPT” starts this workflow. Inventory authorized
  materials with ignore rules disabled and review coverage before confirmation.
- **Visualize approved content:** use
  [`campus-mermaid`](.agents/skills/campus-mermaid/SKILL.md) when a diagram helps.
  Prefer a suitable Mermaid type with the shared style.
- **Change theme geometry, colors, class options, or visual behavior:** read
  [`docs/agent-theme.md`](docs/agent-theme.md) and the affected files under
  `theme/` or `tools/fixtures/`.
- **Build, export, inspect, or diagnose output:** use
  [`campus-beamer-validation`](.agents/skills/campus-beamer-validation/SKILL.md).
  Use the narrowest relevant `make` target.
- **Look up or update citations:** use [`docs/literature.md`](docs/literature.md)
  and read the paper or other authorized primary source before making claims.
- **Change public documentation, packaging, CI, or releases:** inspect the
  affected document and [`CONTRIBUTING.md`](CONTRIBUTING.md), then run the
  checks that cover the change. README files serve people using the template;
  keep preview budgets, generation parameters, packaging internals and maintainer
  procedures in contributor documentation, linked from the README when useful.

Do not read every guide for every edit. `README.md`, `docs/usage.md`,
`docs/class-options.md`, and `make help` are reference material; consult them
when the task touches their subject.

## Non-negotiable boundaries

- Preserve user-provided facts, intent, metadata, citations, and assets. Never
  invent results, quotations, affiliations, dates, permissions, or images.
- Bundle necessary clarifications when an unknown would change the meaning,
  require external/proprietary material, or cross a privacy or safety boundary.
  Routine condensation, layout choices, local inspection, and safe local tests
  are authorized work. Track missing facts in the working outline and report
  them in user messages; never put editorial placeholders in slides or notes.
- Author each compiled user talk as a presentation-ready artifact. Visible
  text must serve the audience; speaker notes must support delivery. Keep
  editing tasks such as TODO, “待完成” and “请替换图片” in user messages.
  Follow [STYLE.md](STYLE.md) for content-based captions, verified citation
  metadata (institution, publication date and citation count with its snapshot
  date/source), and merged, vertically centered table cells for shared row groups.
- Default to the localized compilation date on the cover and one native
  `\backmatter` after the references. Honor explicit event dates, blank dates,
  and requests to omit the closing. Keep native top-right citations unless the
  user requests another style. Widen the citation area first if lines crowd
  the body. Never invent a short citation, change its typography or move it
  to solve a layout issue.
- Keep only the latest private build at `build/main.pdf`, `build/main.pptx`,
  `build/main.notes.pdf` and `build/draft/main/`. Use the same paths on every
  revision, including after a title change. Do not create topic-, date- or
  version-named copies. Use a temporary directory outside `build/` for trials.
  Remove only known obsolete generated copies of this talk. Preserve inputs,
  the approved outline, manual edits and unrelated files.
- Apply the bibliography fitting and corner-citation width policies in
  [STYLE.md](STYLE.md) during authoring and rendered validation. These are agent
  layout decisions, not automatic compiler behavior or global theme changes.
- Develop content in the outline stage: expand the user's free-form draft into
  sections and subsections with substantive explanations, evidence, and sources
  within the supplied purpose/materials. External research, proprietary assets,
  and changes to user-provided facts require prior authorization; unsupported
  claims remain open questions.
- For a new talk or a content-bearing revision, present the detailed outline in
  `build/outline-normalized.md` for confirmation before creating slides or notes.
  During production, focus on layout, concise wording, slide/notes allocation,
  and output validation. Content additions return to outline review; layout
  changes such as splitting a crowded frame can proceed within approved content.
- Keep the institution-neutral `campus` API. School identity and functional
  colors belong in `theme/<name>/profile.tex`, with assets and provenance in the
  same school directory; talk content belongs in `main.tex`,
  `sections/`, `materials/`, and (when needed) `bibliography/main.bib`.
  Write talk chapters directly in `sections/`; `examples/` is the public demo
  area. Do not alter or import demo chapters to make a user talk.
- Ordinary body frames use two header lines: the current `\subsection` above
  the frame title. Give every body frame a meaningful subsection and a title;
  keep single-line headers for generated TOC and references pages. The explicit
  `campusfocus` style is also single-line, with only the bottom footer row.
- Render generated content diagrams at their intended final font size and
  insert exported diagrams at natural size. If a diagram does not fit, first
  adjust its layout, direction, grouping and spacing; then simplify or split
  while preserving meaning. Use TikZ if it remains unsuitable. Do not solve fit
  by shrinking text or rescaling a finished figure. This rule applies across
  diagram tools and authoring workflows.
- Treat compiler output in `build/` as generated. Agent-authored normalized
  outlines are editable working documents; speaker notes live in native `\note`
  commands alongside the TeX frames. Do not
  commit private talks, materials, generated outputs, or local environments.
- Build from the repository root. Keep the `.gitkeep` files in `materials/`,
  `sections/` and `bibliography/`. Add new public source files deliberately to
  `tools/package_source.py`.

## Completion is outcome-based

For a talk, completion means authored source plus aligned speaker notes,
successful PDF and PPTX output, and the checks in the authoring/validation
guides. Do not report a deck as ready without inspecting the rendered pages and
reporting unresolved content gaps or warnings in the delivery message. A gap
that prevents the intended talk from being delivered means the deck is not ready.

For code, theme, or documentation work, completion means the requested change,
the narrowest meaningful tests/checks, and a brief report of what was not run or
could not be verified. Continue through failures caused by the change; stop at
an external dependency or a decision that genuinely needs the user.

## Common entry points

```text
make doctor                 # inspect local prerequisites
make init                   # create a private outline without overwriting it
make test                   # Python regression tests
make draft                  # compile and render the selected entry
make MAIN=examples/example           # build the public demo
make                       # build main.tex, or examples/example.tex if absent
make check-theme            # compile theme fixtures
make dist                   # create the reviewed standalone source ZIP
```

The default entry is `main.tex` when present, otherwise `examples/example.tex`; an
explicit `MAIN` wins. Use `make help` for the complete command list.

## Repository map

- `outline.md`: basic information and the user's free-form draft at the repository root.
  Create it with `make init` when absent. Git ignores this local file.
  Preserve filled content as user input; do not commit it to the public template.
  Source ZIPs use `tools/templates/outline.md` as the starter outline.
- `build/outline-normalized.md`: agent-expanded section/subsection content for
  review; keep approval tied to a specific outline revision.
- `examples/example.tex`, `examples/sections/`, `examples/bibliography/refs.bib`: public reference demo.
- `examples/example-en.tex`, `examples/english/`: English general reference demo; releases include its PDF only.
- `main.tex`, `sections/`, `bibliography/main.bib`, `materials/`: local
  agent-authored talk inputs and sources.
- `theme/`: class, theme implementation, school profile, and code-window style.
- `tools/`: converter, preview, literature, packaging, fixtures, and tests.
- `docs/`: user documentation plus the task-specific agent guides linked above.
- `.agents/skills/`: repository-local authoring and validation task entry points;
  detailed workflows remain in the linked guides.
- `build/`: ignored PDFs, PPTX, notes, previews, logs, and intermediate files.

Keep the default 16:9 layout (or explicitly selected 4:3), primary-color section pages, fixed
footline behavior, and documented asset/license boundaries unless the user asks
for a deliberate design change and confirms its meaning.
