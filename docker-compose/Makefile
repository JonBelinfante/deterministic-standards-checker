PYTHON ?= python3
LOGS ?= logs
# The coverage tool is kept in its own repository and vendored (vendor/python_code_coverage_check/SOURCE; Repository decision 004).
COVTRACE = PYTHONPATH=../vendor/python_code_coverage_check $(PYTHON) -B -m covtrace --package composecheck

SHELL := /bin/bash
.SHELLFLAGS := -o pipefail -c

.PHONY: ship-release py-test py-test-log py-coverage py-branch py-run py-docs py-clauses py-snapshot py-build py-reference release-check plugin-build plugin-install bump versions release py-release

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
py-branch:
	$(COVTRACE)

# The comfort corpus (the standard's examples) must report no findings.
py-run:
	$(PYTHON) -B -m composecheck check --root testdata/comfort --env-file .env.example $$(cd testdata/comfort && ls *.yaml)

# Regenerate the rule tables of the standard from composecheck/data/rules.json.
py-docs:
	$(PYTHON) -B -m tools.standard_docs

# Regenerate the clause manifests (testdata/golden/CMP-*/clauses.txt) from tools/clauses/.
py-clauses:
	$(PYTHON) -B -m tools.make_clauses

# Record the verdict on the comfort corpus as the expected output. Read the diff before committing it.
py-snapshot:
	$(PYTHON) -B -m composecheck check --root testdata/comfort --env-file .env.example --format json $$(cd testdata/comfort && ls *.yaml) > testdata/comfort/expected.json

# The single-file deliverable: dist/composecheck.pyz and its checksum (reproducible; the same bytes every build).
py-build:
	$(PYTHON) -B -m tools.build_zipapp dist

# The reference run for the schema validator (test strategy, section 4). Makes .refvenv/ (git-ignored) with the pinned
# third-party validator, reruns the official validator on testdata/reference/, rewrites the recorded results, and runs
# the reference test. The checker and the suite do not use these packages; this target is the only place they are used.
REFVENV := .refvenv
# The official validator is rerun only when its inputs changed (tools/reference_run.py --current says so, with the standard
# library alone). The same inputs and the pinned packages give the same results, so on a machine that cannot reach the
# package index (an old OpenSSL, for example) an up-to-date record needs no install.
py-reference:
	@$(PYTHON) tools/reference_run.py --current || { \
	  test -x $(REFVENV)/bin/python || $(PYTHON) -m venv $(REFVENV); \
	  $(REFVENV)/bin/pip install -q "jsonschema==4.23.0" "PyYAML==6.0.2" || { \
	    echo "py-reference: the recorded results are out of date and pip cannot install the pinned packages here."; \
	    echo "Install jsonschema==4.23.0 and PyYAML==6.0.2 into $(REFVENV), then run make py-reference again."; exit 1; }; \
	  $(REFVENV)/bin/python tools/reference_run.py; }
	$(PYTHON) -B -m unittest tests.test_reference

# The release check for the single file: two identical builds, and the file runs alone on the corpus.
release-check:
	$(PYTHON) -B -m tools.release_check

# The Claude plugin (decision 012): dist/plugin/ is a marketplace holding compose-standard, with the checker built in.
plugin-build:
	$(PYTHON) -B -m tools.build_plugin dist/plugin

# The whole test pyramid, in order, as the release gate (test strategy, section 13). Stops at the first failure.
# Not covered here: other platforms and Python versions (section 13, gap 1), and the owner's review.
py-release: py-test py-branch py-run py-build release-check plugin-build py-reference
	@echo "py-release: every level passed on this machine. Still to check by hand: other platforms and Python versions (test strategy, section 13)."

# Install the plugin into Claude Code (marketplace under $$HOME/.claude/local-marketplaces/composecheck) and verify it.
plugin-install:
	$(PYTHON) -B -m tools.plugin_install

# Raise the version everywhere, roll the CHANGELOG and write the release record: make bump VERSION=0.2.0 (decision 015).
bump:
	$(PYTHON) -B -m tools.bump_version --version $(VERSION) $(FIRST)

# Say whether every place that states the version agrees with composecheck/version.py.
versions:
	$(PYTHON) -B -m tools.bump_version --check

# Check, build, tag and publish a release: make release TAG=compose-v0.2.0 (add DRY=--dry-run to stop before the tag).
release:
	$(PYTHON) -B -m tools.release --tag $(TAG) $(DRY)

# The whole release in one command, stopping before the tag if anything fails (tools/ship_release.py, Repository decision 002):
# make ship-release VERSION=X.Y.Z [FLAGS="--first --dry-run --no-install"]
ship-release:
	$(PYTHON) ../tools/ship_release.py --flavour docker-compose --version $(VERSION) $(FLAGS)
