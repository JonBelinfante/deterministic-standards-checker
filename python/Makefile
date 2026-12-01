# Developer tasks. The Python checker needs Python 3.12 or later (Python decision 001).
PYTHON ?= python3.12
# The coverage tool is kept in its own repository and vendored (vendor/python_code_coverage_check/SOURCE; Repository decision 004).
COVTRACE = PYTHONPATH=../vendor/python_code_coverage_check $(PYTHON) -B -m covtrace --package pythoncheck
LOGS ?= logs

SHELL := /bin/bash
.SHELLFLAGS := -o pipefail -c

.PHONY: py-test py-test-log py-coverage py-branch py-clauses py-complexity py-docs py-import py-run py-snapshot py-corpus py-build

# Every test.
py-test:
	$(PYTHON) -B -m unittest discover -s tests -t .

# Every test, each named, with the output also kept in logs/ (not in git).
py-test-log:
	mkdir -p $(LOGS)
	$(PYTHON) -B -m unittest discover -s tests -t . -v 2>&1 | tee $(LOGS)/py-test-$$(date -u +%Y%m%dT%H%M%SZ).log

# Line coverage of the package must be 100 per cent (stdlib only; the vendored covtrace).
py-coverage:
	$(COVTRACE) --report lines

# Line and branch (arc) coverage must both be 100 per cent, from one traced run (the vendored covtrace says what it counts).
JOBS ?= 4
py-branch:
	$(COVTRACE) --jobs $(JOBS)

# Regenerate the clause manifests (testdata/golden/PYT-*/clauses.txt) from tools/clauses/.
py-clauses:
	$(PYTHON) -B -m tools.make_clauses

# The functions over a complexity of 8 (Repository decision 003). None is allowed.
py-complexity:
	$(PYTHON) -B -m tools.complexity

# Rewrite the rule tables of the standard from pythoncheck/data/rules.json. The standard must not change (PRD AC5).
py-docs:
	$(PYTHON) -B -m tools.standard_docs

# Copy one family of rules from the standard into rules.json: make py-import FAMILY="STRUCT IMP".
py-import:
	$(PYTHON) -B -m tools.import_family $(FAMILY)

# Check the comfort files. Every file must conform.
py-run:
	$(PYTHON) -B -m pythoncheck check --root testdata/comfort inventory.py line_report.py test_text_stats.py text_stats.py

# Record the verdict on the comfort files. Read the diff.
py-snapshot:
	$(PYTHON) -B -m pythoncheck check --root testdata/comfort --format json inventory.py line_report.py test_text_stats.py text_stats.py > testdata/comfort/expected.json

# Run the checker on the corpus and record what each file breaks. Read the diff.
py-corpus:
	$(PYTHON) -B -m tools.make_corpus

# The single file: dist/pythoncheck.pyz and dist/pythoncheck.pyz.sha256 (reproducible).
py-build:
	$(PYTHON) -B -m tools.build_zipapp dist
