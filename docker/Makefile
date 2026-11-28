PYTHON ?= python3
# The coverage tool is kept in its own repository and vendored (vendor/python_code_coverage_check/SOURCE; Repository decision 004).
COVTRACE = PYTHONPATH=../vendor/python_code_coverage_check $(PYTHON) -B -m covtrace --package dockerfilecheck
LOGS ?= logs

SHELL := /bin/bash
.SHELLFLAGS := -o pipefail -c

.PHONY: ship-release py-test py-test-log py-coverage py-branch py-clauses py-docs py-run py-scripts py-snapshot py-build release-check plugin-build plugin-install py-release bump versions release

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

# Regenerate the clause manifests (testdata/golden/DKF-*/clauses.txt) from tools/clauses/.
py-clauses:
	$(PYTHON) -B -m tools.make_clauses

# Rewrite the rule tables of the standard from dockerfilecheck/data/rules.json (a family with no rule in the catalogue keeps its table as written).
py-docs:
	$(PYTHON) -B -m tools.standard_docs

# Check the reference Dockerfiles of the standard; the verdict must be "conforms" (exit 0).
py-run:
	$(PYTHON) -B -m dockerfilecheck check --root testdata/comfort $$(cd testdata/comfort && ls *.Dockerfile)

# The Bash scripts the corpus Dockerfiles copy in and run (decision 002) are checked by the Bash checker, as a separate process: this
# flavour never imports or calls it. Needs ../bash. Every script must conform (exit 0).
SCRIPTS := $(CURDIR)/corpus/scripts
py-scripts:
	cd ../bash && $(PYTHON) -B -m bashcheck check --root $(SCRIPTS) $(SCRIPTS)/*.sh

# Record the verdict on the reference Dockerfiles as testdata/comfort/expected.json (read the diff; AC18).
py-snapshot:
	$(PYTHON) -B -m dockerfilecheck check --root testdata/comfort --format json $$(cd testdata/comfort && ls *.Dockerfile) > testdata/comfort/expected.json

# The single-file deliverable: dist/dockerfilecheck.pyz and its checksum (reproducible; the same bytes every build).
py-build:
	$(PYTHON) -B -m tools.build_zipapp dist

# The release check for the single file: two identical builds, and the file runs alone on the reference Dockerfiles.
release-check:
	$(PYTHON) -B -m tools.release_check

# The whole test pyramid, in order, as the release gate (test strategy, section 13). Stops at the first failure.
# Not covered here: other platforms and Python versions (section 13, gap 1), and the owner's review.
py-release: py-test py-branch py-run py-scripts py-build release-check plugin-build
	@echo "py-release: every level passed on this machine. Still to check by hand: other platforms and Python versions (test strategy, section 13)."

# Raise the version everywhere, roll the CHANGELOG and write the release record: make bump VERSION=0.2.0 (decision 007).
bump:
	$(PYTHON) -B -m tools.bump_version --version $(VERSION) $(FIRST)

# Say whether every place that states the version agrees with dockerfilecheck/version.py.
versions:
	$(PYTHON) -B -m tools.bump_version --check

# Check, build, tag and publish a release: make release TAG=dockerfile-v0.2.0 (add DRY=--dry-run to stop before the tag).
release:
	$(PYTHON) -B -m tools.release --tag $(TAG) $(DRY)

# The Claude plugin (decision 008): dist/plugin/ is a marketplace holding dockerfile-standard, with the checker built in.
plugin-build:
	$(PYTHON) -B -m tools.build_plugin dist/plugin

# Install the plugin into Claude Code (marketplace under $$HOME/.claude/local-marketplaces/dockerfilecheck) and verify it.
plugin-install:
	$(PYTHON) -B -m tools.plugin_install

# The whole release in one command, stopping before the tag if anything fails (tools/ship_release.py, Repository decision 002):
# make ship-release VERSION=X.Y.Z [FLAGS="--first --dry-run --no-install"]
ship-release:
	$(PYTHON) ../tools/ship_release.py --flavour docker --version $(VERSION) $(FLAGS)
