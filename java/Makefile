# Developer tasks for the Java checker. It needs Python 3.12 or later.
PYTHON ?= python3.12
COVTRACE = PYTHONPATH=../vendor/python_code_coverage_check $(PYTHON) -B -m covtrace --package javacheck --timings tools/class_seconds.json
JOBS ?= 4
REAL ?= ../.agent/real-files/proxy/java

SHELL := /bin/bash
.SHELLFLAGS := -o pipefail -c

.PHONY: py-real py-run py-corpus py-test py-branch py-bytes py-clauses py-complexity py-docs py-build release-check py-own py-release bump versions release ship-release plugin-build plugin-install

# The comfort files, relative to their root. tests/test_comfort.py fails if the folder holds any other.
COMFORT := com/example/comfort
COMFORT_FILES := $(addprefix $(COMFORT)/,Currency.java LineCounter.java OrderPricer.java OrderPricerTest.java ReportRunner.java Shape.java)

# Every test.
py-test:
	$(PYTHON) -B -m unittest discover -s tests -t .

# Check the comfort files. Every file must conform (exit 0).
py-run:
	$(PYTHON) -B -m javacheck check --root testdata/comfort $(COMFORT_FILES)

# Run the checker on the corpus and record what each file gives. Read the diff.
py-corpus:
	$(PYTHON) -B -m tools.make_corpus

# Line and branch coverage must both be 100 per cent. The timings balance the
# workers; RECORD=--record refreshes tools/class_seconds.json.
py-branch:
	$(COVTRACE) --jobs $(JOBS) $(RECORD)

# Write the samples whose bytes text cannot hold, from each bytes.json.
py-bytes:
	$(PYTHON) -B -m tools.write_bytes

# Regenerate the clause manifests from tools/clauses/.
py-clauses:
	$(PYTHON) -B -m tools.make_clauses

# The functions over a complexity of 8 (Repository decision 003). None is allowed.
py-complexity:
	$(PYTHON) -B -m tools.complexity

# Rewrite the rule tables of the standard from javacheck/data/rules.json. The standard must not change (PRD AC5).
py-docs:
	$(PYTHON) -B -m tools.standard_docs

# The single file and its checksum, in dist/ (reproducible).
py-build:
	$(PYTHON) -B -m tools.build_zipapp dist

# Parse every .java file under REAL and list the failures, then run every rule on a copy of each with a kind line added and list each file that gives exit 3. Reads only; writes nothing under REAL.
py-real:
	$(PYTHON) -B -m tools.parse_files $(REAL)
	$(PYTHON) -B -m tools.parse_files --rules $(REAL)

# The release check for the single file: built twice (same bytes), and it runs alone on the comfort files.
release-check:
	$(PYTHON) -B -m tools.release_check

# The Python standard on the checker's own Python (Java decision 012): every .py file of javacheck/, tools/ and tests/, judged by the Python checker in ../python.
py-own:
	cd ../python && $(PYTHON) -B -m pythoncheck check --root $(abspath ..) $$(cd .. && find java/javacheck java/tools java/tests -name '*.py' | LC_ALL=C sort | sed "s|^|$(abspath ..)/|")

# The whole test pyramid, in order, as the release gate. There is no oracle step (Java decision 007). The standard's tables and the corpus record must be unchanged.
py-release: py-test py-branch py-complexity py-run py-build release-check plugin-build py-own
	$(PYTHON) -B -m tools.standard_docs --check
	$(PYTHON) -B -m tools.make_corpus --check
	@echo "py-release: every level passed on this machine. Still to check by hand: other platforms (CI covers Ubuntu and macOS on 3.12 to 3.14)."

# Raise the version everywhere it is written, roll the CHANGELOG, write the release record: make bump VERSION=0.2.0 [FIRST=--first].
bump:
	$(PYTHON) -B -m tools.bump_version --version $(VERSION) $(FIRST)

# Say whether every place that states the version agrees with javacheck/version.py.
versions:
	$(PYTHON) -B -m tools.bump_version --check

# Check, build, tag and publish a release: make release TAG=java-v0.2.0 (add DRY=--dry-run to stop before the tag).
release:
	$(PYTHON) -B -m tools.release --tag $(TAG) $(DRY)

# The Claude plugin: dist/plugin/ is a marketplace holding java-standard, with the checker built in.
plugin-build:
	$(PYTHON) -B -m tools.build_plugin dist/plugin

# Build the plugin, add the marketplace to Claude Code, install it and check it (needs `claude` on PATH).
plugin-install:
	$(PYTHON) -B -m tools.plugin_install

# The whole release in one command: make ship-release VERSION=X.Y.Z [FLAGS="--first --dry-run --no-install"]
ship-release:
	$(PYTHON) ../tools/ship_release.py --flavour java --version $(VERSION) $(FLAGS)
