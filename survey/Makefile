# Developer tasks of the survey (Repository decision 007). Run from survey/.
PYTHON ?= python3.12
RUN = cd .. && PYTHONPATH=python:. $(PYTHON) -B
COVTRACE = cd .. && PYTHONPATH=python:vendor/python_code_coverage_check $(PYTHON) -B -m covtrace --root . --package survey --tests survey/tests --jobs 1
CHECKED = $(wildcard *.py tests/*.py)

SHELL := /bin/bash
.SHELLFLAGS := -o pipefail -c

.PHONY: test branch standard check

# Every test.
test:
	$(RUN) -m unittest discover -s survey/tests -t .

# Line and branch coverage must both be 100 per cent.
branch:
	$(COVTRACE)

# The survey meets the Python standard.
standard:
	$(RUN) -m pythoncheck check --root . $(addprefix survey/,$(CHECKED))

# All three.
check: test branch standard
