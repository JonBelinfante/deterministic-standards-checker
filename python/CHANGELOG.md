# Changelog (Python checker)

Each entry says what changed and why. A change to a golden result needs an entry (PRD AC18). Dates are written in words.

## Unreleased

- **A file name that the system refuses is now an input error (exit 2), not a crash.** A name too long for the file system raised `OSError` out of the command line. It now gives `NAME cannot be read` like any other file that cannot be read. No rule and no golden result changes.
- **Internal only: the single file, the release tools and the continuous integration are added** (delivery plan, phase 13). `make py-build` builds `pythoncheck.pyz` reproducibly; `tools/bump_version.py`, `release.py`, `release_pack.py` and `release_check.py` are the Python copy of the release tools; `python-test.yml` compares the verdict across six cells and builds the file; `python-release.yml` rebuilds on a `python-v*.*.*` tag. No rule and no golden result changes.
- **RE-001 and RE-003: a call of `re` in the body of a `try` whose handler catches `re.error` is no longer judged** (approved by Jon). Such a call tests whether a pattern compiles and does not use it, so its pattern may come from outside. The checker's own RE-004 check and its test could not meet the rules otherwise. No other rule changes, and no earlier golden result changes.
- **Internal only: the build of the Python checker has begun.** The package skeleton, the Makefile, the architecture test, the clause tool, the complexity ratchet and the continuous integration workflow are added (delivery plan, phase 0). There is no rule, no verdict and no golden result yet.
