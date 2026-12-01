# Changelog (Python checker)

Each entry says what changed and why. A change to a golden result needs an entry (PRD AC18). Dates are written in words.

## Unreleased

- **RE-001 and RE-003: a call of `re` in the body of a `try` whose handler catches `re.error` is no longer judged** (approved by Jon). Such a call tests whether a pattern compiles and does not use it, so its pattern may come from outside. The checker's own RE-004 check and its test could not meet the rules otherwise. No other rule changes, and no earlier golden result changes.
- **Internal only: the build of the Python checker has begun.** The package skeleton, the Makefile, the architecture test, the clause tool, the complexity ratchet and the continuous integration workflow are added (delivery plan, phase 0). There is no rule, no verdict and no golden result yet.
