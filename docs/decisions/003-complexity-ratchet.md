# Repository decision 003. A complexity limit of 8, kept by a ratchet

Status: **agreed by Jon, 27 November 2026** ("build it with the ratchet test at 8", then "carry on with them all in one go").

## Decision

1. **The limit is 8.** The cyclomatic complexity of every Python function in the three checkers and their tools is at most 8. It is counted as McCabe's method counts it (radon and mccabe), from the syntax tree, with the standard library only: `tools/complexity.py`. It never runs the code.
2. **A ratchet holds the line.** `tools/test_complexity.py` fails when a new function goes over 8, when a function on the baseline (`tools/complexity-baseline.json`) gets worse, or when one gets simpler and its entry has not been lowered (`python3 tools/complexity.py --tighten`). The baseline is empty today, so the test says: no function over 8. The limit is not raised; a function that is too complex is split. `tools-test.yml` runs the test when a package or a `tools/` folder changes.
3. **A refactor is judged locally.** `tools/refactor_check.py` saves the checker's JSON verdict over every sample file of a flavour and later requires the same bytes, the suite passing, and every function in the changed files at most 8. `tools/refactor_loop.py` drives it one file at a time: `accept` commits a file that passes and restores one that does not, keeping the edit as a patch. No model judges whether behaviour is preserved.
4. **Coverage is run once per batch.** The Bash traced run takes 12 to 20 minutes, so it runs after a batch of files, not after each (Bash decision 027, item 9). Each of Bash, Compose and Dockerfile ended at 100 per cent line and branch coverage.
5. **The copies of the tools stay level.** The release and build tools are refactored the same way in the three flavours; `tools/test_drift.py` (Repository decision 002) records the differences that remain.

## Why

Functions of 20 to 44 were hard to read and to test. The limit of 8 is the one the project already used informally.
