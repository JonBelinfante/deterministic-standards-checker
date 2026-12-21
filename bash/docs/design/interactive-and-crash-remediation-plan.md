# Bash checker: crash, temp-file and interactive-script remediation plan

Branch: `feature/bash-interactive-and-crash-fixes`. Scope: `bash/` only. Nothing under `docker-compose/`, `docker/` or `python/` changes.
Trigger: the review of `mac_cleanup.sh` (9 December 2026). Status: T1 to T9 done, merged (PR #33) and released as 1.2.0 on 10 December 2026 (1,625 tests, 100 per cent coverage). Rule and standard changes (T3, T4, T5) need Jon's approval and a CHANGELOG entry (Bash decision 010, AC18).

## Findings that drive the plan

1. BSH-ERR-004 raises `AttributeError` when the statement after `mktemp` is compound (`for`, `if`, `while`). `_judge_mktemp` reads `follower.assigns`, which only a simple command has. An internal error is not a verdict (PRD F4, section 11).
2. One rule failing discards the verdicts of every other rule.
3. A temp file is removed only by a plain `rm -f` in the script's body. An interrupt leaves it behind. The standard already has the `CLEANUP_PATHS` / `trap` pattern (ERR-004, TIR-001/002), but nothing helps a script reach it, and a script that gets the pattern wrong is not told clearly.
4. Interactive scripts (prompts, colour, `[[ -t 0 ]]`) are a stated gap (standard, section 6). The checker still returns a full verdict, so the output claims more than the standard covers.
5. The report gives about 860 findings in rule order. The few that matter at run time are lost among layout findings.

## Tasks

Order matters: T1 and T2 are defects and go first. T3 to T6 each need an agreed design before code.

### T1. Fix the ERR-004 crash (defect)
- **Objective:** `mktemp` followed by any statement, simple or compound, gives a verdict and never an internal error.
- **Expectations:** a failing test is written first and shown to fail with the current code. Fix by reading the follower's assignments through `assignment_words` (or `getattr(..., "assigns", ())`). Golden cases added: pass (`mktemp` then `CLEANUP_PATHS+=` then a loop) and fail (`mktemp` then a `for`/`if`/`while`/`case`, no cleanup line). One pair per compound kind. Clause list and snapshots refreshed.
- **Done when:** `mac_cleanup.sh` gives a verdict with no edits; `make py-test` and `make py-branch` pass at 100 per cent.

### T2. Find the same class of defect elsewhere (defect)
- **Objective:** no other rule crashes on a node kind it did not expect.
- **Expectations:** a test that runs every rule over a fixture holding every statement kind in every position (first, last, before and after each compound kind) and fails on any internal error. Fix each crash found, with its own golden case. Run all rules over the comfort corpus and over `mac_cleanup.sh` as additional evidence.
- **Done when:** the fixture test is in `tests/` and passes; the list of crashes found is recorded in the CHANGELOG.

### T3. Isolate rule failures (design change, decision note)
- **Objective:** if a rule fails internally, the user still gets the other rules' findings, and the run still fails.
- **Expectations:** decision `028` records the choice. The verdict names the failed rule in a fixed, deterministic form and the exit code stays non-zero (it must never read as a pass). Output stays byte-identical across runs (AC1). Test: a rule forced to raise, with the other findings still reported.
- **Open question for Jon:** keep exit code 3 (no verdict) for an internal error, or add a new fail-with-partial-results code?

### T4. Temp-file cleanup (standard and rule work)
- **Objective:** a temp file cannot be left behind by an interrupt or early exit, and the rules say so clearly.
- **Expectations:** audit ERR-004, TIR-001/002, OBS-008 and `runtime.sh` against the `mac_cleanup.sh` pattern (`rm -f` in the body, no trap). Decide whether a gap exists in the rules or only in the script. If a rule is missing (for example "a variable set from `mktemp` must be removed by the EXIT trap, not by an `rm` in the body"), draft the text with reason, fix and principle (P1). Golden pass and fail cases per clause. Fixing the reported script is a worked example in the docs.
- **Done when:** Jon approves the rule text; the rule, catalogue entry (`rules.json`), goldens, test class and `make py-docs` output are in; comfort corpus still passes.

### T5. Interactive scripts: design (no code until approved)
- **Objective:** agree what "interactive" means and which rules apply to such a script.
- **Expectations:** a design note `bash/docs/design/interactive-scripts.md` and decision `029` covering:
  - How a script declares it, for example `# script-kind: executable` plus `# interactive: yes` (the checker never infers, F7).
  - The prompt pattern: reading from `/dev/tty`, a single `ask`/`confirm` helper pair in `runtime.sh`, behaviour when stdin is not a terminal, a `--yes`/`--dry-run` convention.
  - Colour: one palette block, off when stdout is not a terminal or `NO_COLOR` is set.
  - Which existing rules relax (for example `read` handling, `echo -e`, `/dev/tty`), and which stay (no new escape hatches, no inline waivers, PRD section 6).
  - How this fits determinism: output of the checker stays a function of the file only.
- **Done when:** Jon approves the design. The note lists each new or changed rule with draft text.

### T6. Interactive scripts: build
- **Objective:** an interactive script written to the standard passes, and `mac_cleanup.sh` can be converted to it.
- **Expectations:** one task per approved rule, each with class, catalogue entry, goldens, test class. A new comfort-corpus script that is interactive (Jon asks for it, per CLAUDE.md). `runtime.sh` gains the prompt and colour helpers, with `tools/use_runtime.py --refresh` support. Standard version raised, `make py-docs` run.
- **Done when:** the comfort corpus (including the new script) has no findings; `make py-release` gate passes.

### T7. Report presentation: agree, then build
- **Objective:** a reader can see what matters first without any change to the pass/fail verdict.
- **Expectations:** a proposal in `bash/docs/design/report-presentation.md` showing sample output for `mac_cleanup.sh` in two or three layouts, for Jon to pick from. Candidates: (a) findings grouped by principle with P1 first, (b) a summary count per rule and principle before the detail, (c) a `--summary` flag. Constraints: the verdict, rule IDs and ordering stay deterministic; no severity tier, no warning (PRD "pass or fail only"); AC9 to AC11 header unchanged. Existing golden output changes need a CHANGELOG entry.
- **Done when:** Jon picks a layout; it is implemented with tests; snapshots refreshed with the diff read.

### T8. Documentation clean-up
- **Objective:** every Bash design, test and standard document describes the checker as it is after this branch, and the definition of done covers the new behaviour.
- **Expectations:**
  - [bash-checker-solution-design.md](bash-checker-solution-design.md): rule-failure isolation (T3), the prompt and colour helpers and the interactive declaration (T5, T6), the report layout (T7), and the architecture notes for any new module. Remove text that no longer matches the code.
  - [bash-checker-test-strategy.md](bash-checker-test-strategy.md): the every-rule-every-position crash test (T2), the forced rule-failure test (T3), the interactive goldens and comfort script (T6), the report-layout tests (T7). Update the requirement-to-test table and the test counts.
  - [bash-standard.md](../bash-standard.md): new or changed rules and their text, the new standard version and its history entry, section 6 known gaps (interactive scripts removed or narrowed), the kind declaration. Rule tables regenerated with `make py-docs`, never edited by hand.
  - [definition-of-done.md](../definition-of-done.md): add the gates this work introduces (the crash-sweep test passes, an internal error is never a verdict, an interactive comfort script passes, the report layout is stable and byte-identical across runs) and map each to the requirement it proves (PRD IDs). Re-check AC1 to AC18 against the new state.
  - Run `python3 -B -m tools.clause_report` for `clause-coverage.md`, and check cross-references and counts (rules, clauses, tests, coverage) against the real numbers.
- **Done when:** counts quoted in the documents match a fresh run; no document describes removed behaviour; a reader can follow the definition of done from a clean checkout; Jon has reviewed the diff of the standard.

### T9. Close-out
- **Objective:** the branch is ready for Jon to review and, when he asks, to release. Done: merged and released as 1.2.0.
- **Expectations:** `bash/CHANGELOG.md` (every golden change, AC18), `bash/README.md`, root `README.md` and `CLAUDE.md` current (the "Current state" table, counts and the gaps list). Full suite, `make py-branch` at 100 per cent, `make py-run` and the comfort corpus run, and the results reported as they are. No commit until Jon asks; release only when Jon asks.

## Proposed order and checkpoints

| Step | Tasks | Checkpoint |
| --- | --- | --- |
| 1 | T1, T2 | Defects fixed; no approval needed beyond the changelog |
| 2 | T3, T4 design | Jon decides the exit code and the cleanup rule text |
| 3 | T5, T7 design | Jon approves the interactive design and picks a layout |
| 4 | T4, T6, T7 build | Per-rule approval already given at step 2 and 3 |
| 5 | T8, T9 | Documents reviewed by Jon; release gate; release only when Jon asks |

## Out of scope

Docker Compose, Dockerfile and Python flavours; inline waivers; severity tiers; cross-file checks; any change to `mac_cleanup.sh` itself except as a documented worked example.
