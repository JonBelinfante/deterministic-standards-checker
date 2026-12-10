# Developer tasks.
PYTHON ?= python3
# The coverage tool is kept in its own repository and vendored (vendor/python_code_coverage_check/SOURCE; Repository decision 004).
COVTRACE = PYTHONPATH=../vendor/python_code_coverage_check $(PYTHON) -B -m covtrace --package bashcheck \
	--hook tools.covhook:raised_limit --exclude-abstract --timings tools/class_seconds.json

LOGS ?= logs

.PHONY: ship-release py-test py-test-log py-run py-docs py-coverage py-branch py-build release-check py-release plugin-build plugin-compare plugin-install release bump versions

# All Python tests: unit, golden, determinism, safety, architecture.
py-test:
	$(PYTHON) -B -m unittest discover -s tests -t .

# The same tests with every test named, and the whole output kept in $(LOGS)/py-test-<UTC time>.log (copied to
# $(LOGS)/py-test-latest.log) as well as shown. The exit status is the tests' own. The logs are not kept in git.
py-test-log:
	$(PYTHON) -B -m tools.test_log $(LOGS)

# Regenerate the rule tables of the standard from bashcheck/data/rules.json.
py-docs:
	$(PYTHON) -B -m tools.standard_docs

# Try it on the reference scripts.
py-run:
	$(PYTHON) -B -m bashcheck check --root testdata/comfort testdata/comfort/*.sh

# Line coverage of the package must be 100 per cent (stdlib only; the vendored covtrace).
py-coverage:
	$(COVTRACE) --report lines

# Line and branch coverage of the package must both be 100 per cent, from one traced run in four worker processes (JOBS=1 for one;
# RECORD=--record refreshes tools/class_seconds.json).
JOBS ?= 4
py-branch:
	$(COVTRACE) --jobs $(JOBS) $(RECORD)

# The single-file deliverable: dist/bashcheck.pyz and dist/bashcheck.pyz.sha256 (reproducible; decision 013).
py-build:
	$(PYTHON) -B -m tools.build_zipapp dist

# The release check for the single file: built twice (same bytes), and it runs alone on the reference scripts.
release-check:
	$(PYTHON) -B -m tools.release_check

# The whole test pyramid, in order, as the release gate (as for Compose and Dockerfile).
# The whole gate, coverage included (about 12 to 20 minutes, almost all of it the traced run). CI does not run coverage.
py-release: py-test py-branch py-run py-build release-check plugin-build
	@echo "py-release: every level passed on this machine. Still to check by hand: other platforms and Python versions (test strategy, section 13)."

# The Claude plugin (decision 019): dist/plugin/ is a marketplace holding the plugin, with the checker built into it.
plugin-build:
	$(PYTHON) -B -m tools.build_plugin dist/plugin

# AC16: the plugin and the plain checker file give the same bytes on every folder of samples (about 3 minutes).
# Before a release: make plugin-compare, or with the Release file: python3 -B -m tools.plugin_compare --checker FILE
plugin-compare:
	$(PYTHON) -B -m tools.plugin_compare

# Install the plugin into Claude Code (marketplace under $$HOME/.claude/local-marketplaces/bashcheck) and verify it
# (decision 026). By hand instead: python3 -B -m tools.build_plugin --install [DIR], then add the marketplace in Claude Code.
plugin-install:
	$(PYTHON) -B -m tools.plugin_install

# Check, build, tag and publish a release: make release TAG=v0.9.0 (add DRY=--dry-run to stop before the tag).
release:
	$(PYTHON) -B -m tools.release --tag $(TAG) $(DRY)

# Raise the version everywhere, roll the CHANGELOG and write the release record: make bump VERSION=0.4.0 (decision 022).
bump:
	$(PYTHON) -B -m tools.bump_version --version $(VERSION) $(FIRST)

# Say whether every place that states the version agrees with bashcheck/version.py.
versions:
	$(PYTHON) -B -m tools.bump_version --check

# The whole release in one command, stopping before the tag if anything fails (tools/ship_release.py, Repository decision 002):
# make ship-release VERSION=X.Y.Z [FLAGS="--first --dry-run --no-install"]
ship-release:
	$(PYTHON) ../tools/ship_release.py --flavour bash --version $(VERSION) $(FLAGS)
