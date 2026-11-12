# Changelog

Every change to a golden result is recorded here with what changed and why (PRD AC18). Versions follow the checker version in `bashcheck/version.py`. Changes after the baseline below are listed above it, newest first.

## Unreleased

No golden result changes: every golden sample gives the same result, and the verdict on all 1,672 sample scripts is byte-identical to the 0.2.0 baseline. What changed:

- The parser is split from one 1,000-line class into small modules with one job each (cursor, lexer, words, here-documents, one parser for each kind of command, joined by `parser.py`). No behaviour changes. The parser package is covered line for line by the tests.
- A file nested more than 64 levels deep now fails under PRS-001 (`nested more than 64 levels deep`). Before, a deeply nested file made Python fail with a `RecursionError` traceback and exit code 1 (decision 016).
- Checking one file now takes at most 5 seconds. A file over the limit ends the run with exit 3 and no verdict (decision 015, PRD v1.4).
- WSP-007, STX-001 and CFG-006 no longer take time that grows with the square of the file. The finding for every sample script is unchanged (the output on 1,672 sample scripts is byte-identical); only the time changes. The lookup behind WSP-007 is shared with the LAY and WSP rules that ask whether an offset is inside a quoted string or a here-document.
- New option `check --trail FILE` writes a record of every rule execution on every file (decision 017, PRD v1.5, F11 and AC22). Without it nothing changes: the verdict on the 1,672 sample scripts is byte-identical with and without it. The trail has no time, host or absolute path, and is written only after a complete run. FLO-006 can never be reported as applied and clean, because it is applicable only when it has a finding; this is unchanged and now visible.
- Developer tooling, not part of the checker: `make py-test-log` runs the tests with each test named and keeps the output in `logs/` (not in git). The test suite grew from 1,050 to 1,162 tests.
- Documents: PRD v1.4 (the time limit) and v1.5 (the trail; F11, AC3 and AC22), a clarified constitution P8 (the version stays 1), decisions 015, 016 and 017, and the solution design and test strategy brought up to date.

## 0.2.0: first release, the Python checker (baseline)

- 160 rules in 28 families, one class each, against Bash standard version 2 (decision 011) and constitution version 1. Standard library only (decision 008).
- Every rule rests on the approved definitions and on a passing and a failing golden sample for every clause of its text: 1,179 clauses, reviewed with the owner (decision 010).
- Behaviour settled in that review, so that the golden samples and the rule texts agree:
  - OBS-002 also reports `read`, `printf -v`, `mapfile` and `for` writes to `RUN_LOG` outside `start_run_log`.
  - BAN-009 reports a pipe into a shell written with a path (`| /bin/bash`). BAN-010 reports `${!array[0]}`; the index list `${!array[@]}` stays allowed.
  - PLT-001 does not report `readlink -f` or `sort -V`: Appendix A, run on macOS, Debian and Alpine, showed both work everywhere. `readlink` and `sort` left the portability list, so FUN-003 no longer reports a function of either name.
  - The VER-001 table was checked against the Bash NEWS file for 5.0 to 5.3: `GLOBSORT`, `declare -I`, `ulimit -R`, `source -p`, `. -p`, `read -E` and `progcomp_alias` added, and `compat50` to `compat53` removed (they are not `shopt` names).
  - Rule texts clarified: CFG-003, CFG-004, FLO-010, OPT-002, PLT-004, PLT-005, PRS-001, HDR-005 and SEC-005.
- Five reference scripts in `testdata/comfort/` (small, medium and large) pass every rule, including `whole-script-proof.sh`, the large one. The portability corpus (33 checks) passes on macOS, Debian, Alpine and Bash 4.4.
- Single-file build, `dist/bashcheck.pyz`, with identical bytes on macOS and Linux and on Python 3.9 to 3.13 (decision 013).
