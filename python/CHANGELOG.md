# Changelog (Python checker)

Each entry says what changed and why. A change to a golden result needs an entry (PRD AC18). Dates are written in words.

## Unreleased

- **A file that does not parse is judged by STRUCT-001 only** (decided by Jon, 2 December 2026). The standard says such a file "gets no other findings". The code let the token and text rules run on a file that still tokenised, so a file with a syntax error also got layout findings. Now every other rule is not applicable to it. Two golden samples changed: `LAY-003/tabs_after_spaces` and `LAY-006/a_comment_in_a_file_that_does_not_parse` were fail samples and are now pass samples (`a_file_that_does_not_parse`), and their clauses say that the file is not judged.
- **A file name that the system refuses is now an input error (exit 2), not a crash.** A name too long for the file system raised `OSError` out of the command line. It now gives `NAME cannot be read` like any other file that cannot be read. No rule and no golden result changes.
- **Internal only: the single file, the release tools and the continuous integration are added** (delivery plan, phase 13). `make py-build` builds `pythoncheck.pyz` reproducibly; `tools/bump_version.py`, `release.py`, `release_pack.py` and `release_check.py` are the Python copy of the release tools; `python-test.yml` compares the verdict across six cells and builds the file; `python-release.yml` rebuilds on a `python-v*.*.*` tag. No rule and no golden result changes.
- **RE-001 and RE-003: a call of `re` in the body of a `try` whose handler catches `re.error` is no longer judged** (approved by Jon). Such a call tests whether a pattern compiles and does not use it, so its pattern may come from outside. The checker's own RE-004 check and its test could not meet the rules otherwise. No other rule changes, and no earlier golden result changes.
- **Internal only: the build of the Python checker has begun.** The package skeleton, the Makefile, the architecture test, the clause tool, the complexity ratchet and the continuous integration workflow are added (delivery plan, phase 0). There is no rule, no verdict and no golden result yet.
