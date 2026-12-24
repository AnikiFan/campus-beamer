# Campus Beamer: build the PDF, draft previews and PowerPoint export.
# Copyright (C) 2026 Xiao Fan <xiaofan140@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

# Run from the copied template directory. latexmk tracks TeX/BibTeX/assets;
# PPTX is regenerated on each invocation so notes and DPI changes are honored.
.DEFAULT_GOAL := all

# Agent-authored main.tex takes precedence; a fresh copy builds the reference demo.
MAIN ?= $(if $(wildcard main.tex),main,examples/example)
# Accept both explicit paths and the former MAIN=example shorthand.
SOURCE := $(if $(wildcard $(MAIN).tex),$(MAIN).tex,$(if $(wildcard examples/$(MAIN).tex),examples/$(MAIN).tex,$(MAIN).tex))
# One output slot per private project, even when the source is renamed.
# Public demos and maintainer previews must coexist in a release build.
ifneq ($(filter $(CURDIR)/examples/% $(CURDIR)/tools/fixtures/% $(CURDIR)/build/theme-review-%,$(abspath $(SOURCE))),)
ENTRY := $(notdir $(basename $(SOURCE)))
else
ENTRY := main
JOB := -jobname=main
EXPORT := --main-output
RECORD = $(UV) run --frozen python tools/latest_build.py $@ "$(SOURCE)"
endif
# Shared with .latexmkrc and the editor: all generated files stay under build/.
BUILD_DIR := build
DPI ?= 600
DRAFT_DPI ?= 96
PAGES ?= all
UV ?= uv
LATEXMK ?= latexmk
PYTHON ?= python3
OVERLEAF_LANGUAGE ?= chinese
ASPECTRATIO ?= 169

DBLP_HOST ?= dblp.org
CITATION_SOURCE ?= openalex
BIB_OUTPUT ?= build/literature/paper.bib
BIB_REPORT ?= build/literature/paper.json
# Treat input as literal text, including dollar signs and Make expressions.
override QUERY := $(value QUERY)
override DBLP_KEY := $(value DBLP_KEY)
override DOI := $(value DOI)
override CITE_KEY := $(value CITE_KEY)
override DBLP_HOST := $(value DBLP_HOST)
override CITATION_SOURCE := $(value CITATION_SOURCE)
override BIB_OUTPUT := $(value BIB_OUTPUT)
override BIB_REPORT := $(value BIB_REPORT)
override INPUT_BIB := $(value INPUT_BIB)
override THEME := $(value THEME)
override OVERLEAF_LANGUAGE := $(value OVERLEAF_LANGUAGE)
override ASPECTRATIO := $(value ASPECTRATIO)
# Pass text through the environment, so titles/keys are not shell fragments.
export QUERY DBLP_KEY DOI CITE_KEY DBLP_HOST CITATION_SOURCE BIB_OUTPUT BIB_REPORT INPUT_BIB
export THEME OVERLEAF_LANGUAGE ASPECTRATIO

.PHONY: all init pptx pdf pdf-build draft doctor test literature bibtex citations check-theme logo dist overleaf version examples examples-43 theme-previews general-assets tokyo-night-assets undefined-assets eva-assets theme-assets dist-theme-assets release clean help
.PHONY: theme-new theme-preview html html-native pptx-editable pptx-interactive pptx-variants

all: pptx

init:
	$(PYTHON) tools/init_talk.py

theme-new:
	$(PYTHON) tools/theme_contrib.py new --theme "$$THEME"

theme-preview:
	+$(PYTHON) tools/theme_contrib.py preview --theme "$$THEME" --make "$(MAKE)"

HTML_MAIN ?= $(if $(wildcard main.html),main.html,examples/example-wave.html)
html: pdf-build
	$(UV) run --frozen python tools/export_tex_html.py "$(SOURCE)" $(EXPORT) --latexmk "$(LATEXMK)"
	$(RECORD)
	$(LATEXMK) $(JOB) -c "$(SOURCE)"

html-native:
	$(UV) run --frozen python tools/export_html.py "$(HTML_MAIN)" --theme "$${THEME:-general}" --aspect "$$ASPECTRATIO"

pptx: pdf-build
	$(UV) run --frozen python tools/export_presentation.py "$(SOURCE)" $(EXPORT) --dpi "$(DPI)" --latexmk "$(LATEXMK)"
	$(RECORD)
	$(LATEXMK) $(JOB) -c "$(SOURCE)"

pptx-editable: pdf-build
	$(UV) run --frozen python tools/export_presentation.py "$(SOURCE)" $(EXPORT) --dpi "$(DPI)" --latexmk "$(LATEXMK)" --editable-text
	$(RECORD)
	$(LATEXMK) $(JOB) -c "$(SOURCE)"

# Optional macro-enabled version, with a separate macro-free editable copy.
pptx-interactive: pptx-editable
	$(UV) run --frozen python tools/export_interactive.py "$(BUILD_DIR)/$(ENTRY).editable.pptx" "$(BUILD_DIR)/$(ENTRY).editable-slides.pdf" "$(BUILD_DIR)/$(ENTRY).interactive.pptm"
	$(RECORD)

# Serialize these builds even under make -j: their TeX intermediates are shared.
pptx-variants:
	$(MAKE) pptx MAIN="$(MAIN)" DPI="$(DPI)"
	$(MAKE) pptx-interactive MAIN="$(MAIN)" DPI="$(DPI)"

pdf: pdf-build
	$(RECORD)
	$(LATEXMK) $(JOB) -c "$(SOURCE)"

pdf-build:
	$(LATEXMK) $(JOB) -xelatex -interaction=nonstopmode -halt-on-error -file-line-error "$(SOURCE)"
	$(UV) run --frozen python tools/add_video_posters.py "$(BUILD_DIR)/$(ENTRY).pdf"

# Use the final layout, but skip high-DPI PPTX conversion and notes validation.
draft: pdf-build
	$(UV) run --frozen python tools/draft_preview.py "$(BUILD_DIR)/$(ENTRY).pdf" --log "$(BUILD_DIR)/$(ENTRY).log" --output "$(BUILD_DIR)/draft/$(ENTRY)" --dpi "$(DRAFT_DPI)" --pages "$(PAGES)"
	$(RECORD)
	$(LATEXMK) $(JOB) -c "$(SOURCE)"

doctor:
	$(PYTHON) tools/doctor.py

test:
	$(UV) run --frozen python -m unittest discover -s tools/tests -v

# Read-only network queries. Bibliography output is staged under build/;
# reviewing/merging into bibliography/main.bib remains an explicit authoring step.
literature:
	@$(PYTHON) tools/literature.py --make-target search

bibtex:
	@$(PYTHON) tools/literature.py --make-target fetch

citations:
	@$(PYTHON) tools/literature.py --make-target citations

check-theme:
	$(UV) run --frozen python tools/check_theme.py

# Build the shared public feature tour with each non-default profile.
# General PDF/PPTX is built separately by release; other profiles are PDF-only.
examples:
	$(MAKE) pdf MAIN=examples/example-tsinghua
	$(MAKE) pdf MAIN=examples/example-pcl
	$(MAKE) pdf MAIN=examples/example-tokyo-night
	$(MAKE) pdf MAIN=examples/example-undefined
	$(MAKE) pdf MAIN=examples/example-eva

# Review all themes at 4:3; only Chinese general enters the release.
examples-43:
	$(MAKE) pdf MAIN=examples/example-43
	$(MAKE) pdf MAIN=examples/example-en-43
	$(MAKE) pdf MAIN=examples/example-tsinghua-43
	$(MAKE) pdf MAIN=examples/example-pcl-43
	$(MAKE) pdf MAIN=examples/example-tokyo-night-43
	$(MAKE) pdf MAIN=examples/example-undefined-43
	$(MAKE) pdf MAIN=examples/example-eva-43

general-assets:
	$(UV) run --frozen python tools/generate_general_assets.py

tokyo-night-assets:
	$(UV) run --frozen python tools/generate_general_assets.py --theme tokyo-night

eva-assets:
	$(UV) run --frozen python tools/generate_general_assets.py --theme eva

undefined-assets:
	$(UV) run --frozen python tools/generate_general_assets.py --theme undefined

theme-assets:
	$(PYTHON) tools/theme_assets.py download --theme "$$THEME"

dist-theme-assets:
	$(PYTHON) tools/theme_assets.py package --theme "$$THEME"

theme-previews:
	$(MAKE) pdf MAIN=examples/example
	$(MAKE) pdf MAIN=examples/example-en
	$(MAKE) pdf MAIN=examples/example-tsinghua
	$(MAKE) pdf MAIN=examples/example-pcl
	$(MAKE) pdf MAIN=examples/example-tokyo-night
	$(MAKE) pdf MAIN=examples/example-undefined
	$(MAKE) pdf MAIN=examples/example-eva
	$(UV) run --frozen python tools/render_theme_previews.py \
		--pdf build/example.pdf --theme general \
		--pdf build/example-tsinghua.pdf --theme tsinghua \
		--pdf build/example-pcl.pdf --theme pcl \
		--pdf build/example-tokyo-night.pdf --theme tokyo-night \
		--pdf build/example-undefined.pdf --theme undefined \
		--pdf build/example-eva.pdf --theme eva --english-pdf build/example-en.pdf --update-readme

logo:
	$(UV) run --frozen python tools/generate_logo.py

dist:
	$(UV) run --frozen python tools/package_source.py

# Public demo only; no TeX, uv or third-party Python packages needed.
overleaf:
	$(PYTHON) tools/package_overleaf.py --theme "$${THEME:-general}" --language "$$OVERLEAF_LANGUAGE" --aspectratio "$$ASPECTRATIO"

version:
	@$(UV) version --short

# Keep these steps sequential: successful builds clean shared intermediates.
# Always release the public demo, even when a private main.tex exists locally.
release:
	$(UV) lock --check --offline
	$(MAKE) test
	$(MAKE) check-theme
	$(MAKE) draft MAIN=examples/example
	$(MAKE) MAIN=examples/example DPI="$(DPI)"
	$(MAKE) pdf MAIN=examples/example-en
	$(MAKE) pdf MAIN=examples/example-43
	$(MAKE) examples DPI="$(DPI)"
	$(UV) run --frozen python tools/render_theme_previews.py --check-only \
		--pdf build/example.pdf --theme general \
		--pdf build/example-tsinghua.pdf --theme tsinghua \
		--pdf build/example-pcl.pdf --theme pcl \
		--pdf build/example-tokyo-night.pdf --theme tokyo-night \
		--pdf build/example-undefined.pdf --theme undefined \
		--pdf build/example-eva.pdf --theme eva --english-pdf build/example-en.pdf
	$(MAKE) dist
	$(UV) run --frozen python tools/package_release.py --version "$$($(UV) version --short)"

# Retain PDF, PPTX, notes, sources and assets. Successful public build targets
# clean LaTeX intermediates; this explicit target is also available after a
# failed build, once its logs have been inspected.
clean:
	$(LATEXMK) $(JOB) -c "$(SOURCE)"

help:
	@printf '%s\n' \
	  'make                 Build main.tex when present, otherwise examples/example.tex (PDF + PPTX, 600 DPI)' \
	  'make init            Create a private outline.md from the starter; preserve an existing draft' \
	  'make theme-new THEME=my-theme      Create a theme starter without overwriting existing files' \
	  'make theme-preview THEME=my-theme  Preview the public demo in 16:9 and 4:3' \
	  'make MAIN=examples/example    Build the bundled reference demo explicitly' \
	  'make DPI=200         Build a smaller preview' \
	  'make html            Build browser slides from the same TeX entry as the PDF' \
	  'make html-native     Build a native HTML deck (HTML_MAIN=main.html, THEME=general)' \
	  'make pptx-editable   Editable text and template objects in build/main.editable.pptx' \
	  'make pptx-interactive  Experimental VBA search/history in build/main.interactive.pptm' \
	  'make pptx-variants   Build image PPTX, editable PPTX and experimental interactive PPTM' \
	  'make draft           Compile PDF and render 96-DPI page previews + layout report' \
	  'make draft PAGES=2,5-8  Preview selected PDF pages (1-based); no PPTX export' \
	  'make MAIN=talk       Build talk.tex -> build/main.pdf and build/main.pptx with native TeX speaker notes' \
	  'make pdf             Build PDF, then remove LaTeX intermediates on success' \
	  'make doctor          Check default tools, TeX packages and fonts without building' \
	  'make test            Run Python regression tests via uv (offline)' \
	  'make literature QUERY="paper title"  Search DBLP; return JSON candidates' \
	  'make bibtex DBLP_KEY=conf/... CITE_KEY=MyPaper  Stage BibTeX + citation snapshot in build/literature/' \
	  'make citations DOI=10.../...  Query DOI-matched citation count + source/date' \
	  '  CITATION_SOURCE=openalex (default), semantic-scholar, or none (BibTeX only)' \
	  'make check-theme     Compile theme fixtures without changing main output' \
	  'make examples        Build all non-default theme PDF samples' \
	  'make examples-43     Build all 4:3 review PDFs (including English general)' \
	  'make general-assets  Rebuild general-theme icon, wordmarks and abstract background' \
	  'make eva-assets      Rebuild EVA vectors from editable TeX sources' \
	  'make undefined-assets    Rebuild the undefined eye and wordmark' \
	  'make tokyo-night-assets  Rebuild Tokyo Night vectors from editable TeX sources' \
	  'make theme-assets THEME=tokyo-night|undefined|eva|tsinghua|pcl  Download latest assets for one theme (Python only)' \
	  'make dist-theme-assets THEME=tokyo-night|undefined|eva|tsinghua|pcl  Package reviewed assets for one theme' \
	  'make theme-previews   Build theme samples and refresh README preview images' \
	  'make logo            Rebuild project logo SVGs and PDF/PNG previews' \
	  'make dist            Create a standalone source ZIP in build/dist/' \
	  'make overleaf        Create an uploadable general Chinese 16:9 ZIP (Make + Python only)' \
	  '  THEME=tsinghua OVERLEAF_LANGUAGE=english ASPECTRATIO=43  Select theme, language and ratio' \
	  'make version         Show the project version from pyproject.toml' \
	  'make release         Test, build all public examples and package versioned release artifacts (600 DPI)' \
	  'make clean           Remove LaTeX intermediates; retain PDF/PPTX and sources' \
	  'PDF/PPTX, generated notes and TeX intermediates go in build/; previews go in build/draft/' \
	  'Style files live in theme/; .latexmkrc configures the TeX search path' \
	  'Bibliography databases live in bibliography/; Docker files live in docker/' \
	  'Prerequisites: GNU Make, uv, XeLaTeX, latexmk, biber and the template TeX packages' \
	  'Local video export also needs FFmpeg (included in the Docker image)'
