# Developer tasks for the Markdown checker. It needs Python 3.12 or later.
PYTHON ?= python3.12
COVTRACE = PYTHONPATH=../vendor/python_code_coverage_check $(PYTHON) -B -m covtrace --package markdowncheck
JOBS ?= 4

SHELL := /bin/bash
.SHELLFLAGS := -o pipefail -c

.PHONY: py-test py-branch py-bytes py-clauses py-complexity py-docs py-build py-reference

# Every test.
py-test:
	$(PYTHON) -B -m unittest discover -s tests -t .

# Write the samples whose bytes text cannot hold, from each bytes.json.
py-bytes:
	$(PYTHON) -B -m tools.write_bytes

# Run the checker on the corpus and record what each file gives. Read the diff.
.PHONY: py-corpus
py-corpus:
	$(PYTHON) -B -m tools.make_corpus

# Line and branch coverage must both be 100 per cent.
py-branch:
	$(COVTRACE) --jobs $(JOBS)

# Regenerate the clause manifests from tools/clauses/.
py-clauses:
	$(PYTHON) -B -m tools.make_clauses

# The functions over a complexity of 8 (Repository decision 003). None is allowed.
py-complexity:
	$(PYTHON) -B -m tools.complexity

# Rewrite the rule tables of the standard from markdowncheck/data/rules.json.
py-docs:
	$(PYTHON) -B -m tools.standard_docs

# Check the comfort files. Every file must conform (AC13).
.PHONY: py-run
py-run:
	$(PYTHON) -B -m markdowncheck check --root testdata/comfort $(notdir $(wildcard testdata/comfort/*.md))

# The single file and its checksum, in dist/ (reproducible).
py-build:
	$(PYTHON) -B -m tools.build_zipapp dist

# Compare the parser with cmark 0.31.2 (Markdown decision 007). It needs cmark
# and the examples in .oracle/, and exits 3 without them (make then says Error 3).
py-reference:
	$(PYTHON) -B -m tools.compare_cmark

# The release check for the single file: built twice (same bytes), and it runs alone on the reference files.
.PHONY: release-check
release-check:
	$(PYTHON) -B -m tools.release_check

# The Claude plugin: dist/plugin/ is a marketplace holding markdown-standard, with the checker built in.
.PHONY: plugin-build
plugin-build:
	$(PYTHON) -B -m tools.build_plugin dist/plugin

# The whole test pyramid, in order, as the release gate. The standard's tables and the corpus record must be unchanged.
.PHONY: py-release
py-release: py-test py-branch py-complexity py-run py-build release-check plugin-build plugin-compare py-reference
	$(PYTHON) -B -m tools.standard_docs --check
	$(PYTHON) -B -m tools.make_corpus --check
	@echo "py-release: every level passed on this machine. Still to check by hand: other platforms (CI covers Ubuntu and macOS on 3.12 to 3.14)."

# Raise the version everywhere it is written, roll the CHANGELOG, write the release record: make bump VERSION=1.0.0 [FIRST=--first].
.PHONY: bump
bump:
	$(PYTHON) -B -m tools.bump_version --version $(VERSION) $(FIRST)

# Say whether every place that states the version agrees with markdowncheck/version.py.
.PHONY: versions
versions:
	$(PYTHON) -B -m tools.bump_version --check

# Check, build, tag and publish a release: make release TAG=markdown-v1.0.0 (add DRY=--dry-run to stop before the tag).
.PHONY: release
release:
	$(PYTHON) -B -m tools.release --tag $(TAG) $(DRY)

# The whole release in one command: make ship-release VERSION=X.Y.Z [FLAGS="--first --dry-run --no-install"]
.PHONY: ship-release
ship-release:
	$(PYTHON) ../tools/ship_release.py --flavour markdown --version $(VERSION) $(FLAGS)

# Build the plugin, add the marketplace to Claude Code, install it and check it (needs `claude` on PATH).
.PHONY: plugin-compare
# AC16: the plugin and the plain checker file give the same bytes on every folder of samples.
# With the Release file: python3.12 -B -m tools.plugin_compare --checker FILE
plugin-compare:
	$(PYTHON) -B -m tools.plugin_compare

.PHONY: plugin-install
plugin-install:
	$(PYTHON) -B -m tools.plugin_install
