# Markdown decision 012. The checker's own Python and the Python standard

Status: **proposed with the design, 17 December 2026, for Jon. Not approved.** The guide leaves it to Jon (Part B, T0-5).

## The question

AC14 does not apply: the checker is Python, outside the Markdown standard. But every tracked Python file of the repository outside `vendor/`, `testdata/` and `corpus/` passes the Python checker (`CLAUDE.md`), and only `python/` has a test that fails on a new finding. The guide proposes the same guard for a new flavour.

## Recommendation

For this dry run, **no guard in the suite.** Every Python file of `markdown/` starts with its `# python-kind:` line, and at acceptance (delivery plan, A-5) the Python checker is run on `markdowncheck/`, `tools/` and `tests/` as a separate process and must report no finding. The flavour stays independent: its suite never runs another flavour's checker.

## Why

The flavour is a throwaway dry run, scoped small. A guard test would make the Markdown suite depend on the `python/` folder, which the independence decisions (Compose decision 001, Python decision 004) avoid.

## Option not recommended for now

A test in `markdown/tests/` that runs the Python checker from `python/` and compares with an empty baseline. It closes the `CLAUDE.md` gap "no guard against new findings" for this folder, at the cost of a dependency between flavours. Choose it if the flavour is kept.
