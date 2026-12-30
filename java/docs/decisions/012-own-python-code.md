# Java decision 012. The checker's own Python

Status: **proposed with the design, 22 December 2026, for Jon. Approved by Jon with the design on 22 December 2026.**

## Decision

1. AC14 is not applicable (PRD section 16, Repository decision 010, item 6): the checker is Python, and the Java standard judges Java.
2. The checker's Python still meets the Python standard by the repository's rule (`CLAUDE.md`): every tracked Python file outside `vendor/`, `testdata/` and `corpus/` passes the Python checker, starts with its `# python-kind:` line, and has no function over complexity 8 (Repository decision 003).
3. This is **checked at acceptance (A-5) and in `make py-release`, not by a test in the suite**, as Markdown decision 012 does: the Python checker is run from `python/` as `python3.12 -B -m pythoncheck check --root .. FILE...` with every `.py` file of `java/javacheck/`, `java/tools/` and `java/tests/` named, and must exit 0.
4. A rule of the Python standard that the Java checker's code cannot meet is a change to that rule, through Jon, never a suppression.

## Why

The repository rule applies to the new folder, and Python keeps a test that fails on a new finding (`test_own_standard.py`). Markdown chose to check once. A test in the Java suite would make the Java flavour depend on the Python checker, against the independence of the flavours (Compose decision 001), so the run stays outside the suite.

## Option for Jon

A test in `java/tests/` that runs the Python checker and compares with an empty baseline, as `python/tests/test_own_standard.py` does. It closes the "no guard against new findings" open item for this folder, and makes the suite depend on the Python checker being present. Not recommended.
