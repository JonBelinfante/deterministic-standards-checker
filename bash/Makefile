# Developer tasks.
PYTHON ?= python3

LOGS ?= logs

.PHONY: py-test py-test-log py-run py-docs py-build plugin-build plugin-install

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

# The single-file deliverable: dist/bashcheck.pyz and dist/bashcheck.pyz.sha256 (reproducible; decision 013).
py-build:
	$(PYTHON) -B -m tools.build_zipapp dist

# The Claude plugin (decision 019): dist/plugin/ is a marketplace holding the plugin, with the checker built into it.
plugin-build:
	$(PYTHON) -B -m tools.build_plugin dist/plugin

# The same, written to $(PLUGIN_DIR) (default: $$HOME/.claude/local-marketplaces/bashcheck). Then add it in Claude Code.
plugin-install:
	$(PYTHON) -B -m tools.build_plugin --install $(PLUGIN_DIR)
