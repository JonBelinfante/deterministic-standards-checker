# Developer tasks. The Python checker needs Python 3.12 or later (Python decision 001).
PYTHON ?= python3.12
# The coverage tool is kept in its own repository and vendored (vendor/python_code_coverage_check/SOURCE; Repository decision 004).
COVTRACE = PYTHONPATH=../vendor/python_code_coverage_check $(PYTHON) -B -m covtrace --package pythoncheck
LOGS ?= logs
# black for the fixers, installed by `make fixer-env` (dist/ is not in git). Only black is put on PATH, from
# its own folder, so that no other command runs with the interpreter or the packages of that environment.
FIXER_ENV = dist/fixer-env
FIXER_BIN = dist/fixer-bin
export PATH := $(CURDIR)/$(FIXER_BIN):$(PATH)

SHELL := /bin/bash
.SHELLFLAGS := -o pipefail -c

.PHONY: fixer-env py-fixer-branch py-test py-test-log py-coverage py-branch py-clauses py-complexity py-docs py-import py-run py-snapshot py-corpus py-build release-check py-release bump versions release ship-release plugin-build plugin-install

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

# The pinned black that `pyfix fix` and `strsplit` need.
fixer-env:
	$(PYTHON) -m venv $(FIXER_ENV)
	$(FIXER_ENV)/bin/pip install --require-hashes --only-binary :all: -r tools/fixer/requirements.txt
	mkdir -p $(FIXER_BIN)
	ln -sf ../fixer-env/bin/black $(FIXER_BIN)/black

# Line and branch coverage of the fixers must both be 100 per cent. Needs black (make fixer-env).
py-fixer-branch:
	PYTHONPATH=../vendor/python_code_coverage_check $(PYTHON) -B -m covtrace --package tools/fixer --tests tests/fixer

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

# The release check for the single file: built twice (same bytes), and it runs alone on the reference files.
release-check:
	$(PYTHON) -B -m tools.release_check

# The whole test pyramid, in order, as the release gate. The standard's tables and the corpus record must be unchanged.
py-release: py-test py-branch py-fixer-branch py-complexity py-run py-build release-check plugin-build
	$(PYTHON) -B -m tools.standard_docs --check
	$(PYTHON) -B -m tools.make_corpus --check
	@echo "py-release: every level passed on this machine. Still to check by hand: other platforms (CI covers Ubuntu and macOS on 3.12 to 3.14)."

# Raise the version everywhere it is written, roll the CHANGELOG, write the release record: make bump VERSION=1.0.0 [FIRST=--first].
bump:
	$(PYTHON) -B -m tools.bump_version --version $(VERSION) $(FIRST)

# Say whether every place that states the version agrees with pythoncheck/version.py.
versions:
	$(PYTHON) -B -m tools.bump_version --check

# Check, build, tag and publish a release: make release TAG=python-v1.0.0 (add DRY=--dry-run to stop before the tag).
release:
	$(PYTHON) -B -m tools.release --tag $(TAG) $(DRY)

# The whole release in one command: make ship-release VERSION=X.Y.Z [FLAGS="--first --dry-run --no-install"]
ship-release:
	$(PYTHON) ../tools/ship_release.py --flavour python --version $(VERSION) $(FLAGS)

# The Claude plugin: dist/plugin/ is a marketplace holding python-standard, with the checker built in.
plugin-build:
	$(PYTHON) -B -m tools.build_plugin dist/plugin

# Build the plugin, add the marketplace to Claude Code, install it and check it (needs `claude` on PATH).
plugin-install:
	$(PYTHON) -B -m tools.plugin_install
