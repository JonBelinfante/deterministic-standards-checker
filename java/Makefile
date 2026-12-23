# Developer tasks for the Java checker. It needs Python 3.12 or later.
PYTHON ?= python3.12
COVTRACE = PYTHONPATH=../vendor/python_code_coverage_check $(PYTHON) -B -m covtrace --package javacheck
JOBS ?= 4
REAL ?= ../.agent/real-files/proxy/java

SHELL := /bin/bash
.SHELLFLAGS := -o pipefail -c

.PHONY: py-real py-test py-branch py-bytes py-clauses py-complexity py-docs py-build

# Every test.
py-test:
	$(PYTHON) -B -m unittest discover -s tests -t .

# Line and branch coverage must both be 100 per cent.
py-branch:
	$(COVTRACE) --jobs $(JOBS)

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

# Parse every .java file under REAL and list the failures. Reads only; writes nothing.
py-real:
	$(PYTHON) -B -m tools.parse_files $(REAL)
