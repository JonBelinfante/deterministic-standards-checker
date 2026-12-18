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
