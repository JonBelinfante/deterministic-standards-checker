# Phase T: state

Where the build of the agents and their tools is now. Overwritten as it moves; the history is in [phase-t-journal.md](phase-t-journal.md). The plan is [Phase T](../agents/README.md#phase-t-building-the-agents-and-tools).

**Now:** step 3, built one stage at a time in the order of a flavour build ([tools spec](../../tools/agent_tools/README.md#order-of-building)). Stages 1 (the standard phase) and 2 (design and plan) are done.

**Next action:** stage 3, set up and build the core: `new_flavour` and agents 5 (scaffolder), 6 (parser builder) and 7 (facts builder).

**Waiting on Jon:** nothing. The trial copy can be deleted when Jon says so.

**Open for stage 3:** `rules_lint` and `gate` take a flavour from `flavours.json`, and the standard drafter runs `rules_lint` before the scaffolder has made the flavour. Decide whether the orchestrator adds the record first or `new_flavour` runs earlier.

| Step 1 | Status |
|---|---|
| `flavours.json`, `common.py`, `gate`, `report_check` | Done, commit `ea1d750d` |
| `golden_lint`, `golden_one`, `golden_freeze`, `rule_skeleton` | Done, commit `e0082712` |
| `rules_lint`, `mutate` | Done, commit `01f6c5c5` |
| `--root` on `gate`, `golden_lint`, `rules_lint` | Done |
| Hook `guard.py`: policies `clause-author`, `golden-protected`, `rule-implementer`, `verifier` | Done, tested, including in live agents |
| Agents 9, 10, 11 in `.claude/agents/` | Done, each smoke-tested in a fresh session |

| Later | Status |
|---|---|
| Step 2: trial on the Python DOC family | Done; bar 2 failed, loop accepted |
| Step 3: the remaining tools, hooks and agents | Stages 1 and 2 of 5 done |

**Blockers for the trial:** none. All were settled on 16 December 2026; what was learnt is in the journal.

**The trial's files** are in [phase-t-trial/](phase-t-trial/): `build_trial.py` rebuilds the copy from HEAD, `runbook.md` becomes the copy's `TRIAL.md`, and `score_trial.py TREE` answers pass bars 2 and 3 from this repository once the trial has finished. Before any agent runs, the copy's Python suite has exactly two failing tests (`test_every_file_passes_every_rule`, `test_the_stage_table_names_every_rule`); with the original DOC code dropped back in, every gate passes.

**For Jon, before a real flavour build (not the trial):** whether to set `worktree.baseRef` to `head` in this repository's settings. It would also change how Jon's own `--worktree` sessions branch.

**To remember for step 2:**

- No flavour has a `rules-approved.json`. Generate the trial copy's from `data/rules.json` before the clause author starts, and build `rules_lint` so that it works when the file is absent.
- The trial copy must still be a git repository, with one fresh commit of the stripped tree, or agent 10's worktree cannot be made. Accept workspace trust on it, or the hooks will not run.
- Other answer keys to move out of the trial copy: the DOC findings in `python/corpus/`, any DOC detection in the `docs` fixer, and DOC readings in the Python delivery plan. The corpus record can then be a second hidden check.
- The `mutate` result for the released DOC code is [phase-t-doc-baseline.json](phase-t-doc-baseline.json). It quotes that code, so it must not be in the trial copy.
- Check an implementer's worktree with `golden_freeze check MANIFEST --root WORKTREE`, run from the main checkout.
- While the DOC rules are stubs, the golden, corpus and comfort-snapshot tests fail and the rest of the Python suite passes. A stub reports "not applicable", which is what moves the snapshot.

**To remember for step 3:**

- `plan.py` reads a bar escaped in a table cell and `common.tables` does not. `dod_evidence` (stage 5) is specified to read its tables with `common`.
- The architect proposes a new flavour's record as `<folder>/docs/design/flavour-record.json`. That is a possible source for the record in stage 3.
- `new_flavour` is specified to copy Compose by default. A new flavour needs Python's registry layout (family modules), which is what `rule_skeleton` supports.
- Python's `test_golden` and `test_clauses` fail on samples or clauses for a rule that is not built yet. The `new_flavour` templates of both must check against `rules-approved.json`, or early clause work breaks the suite.

**Branch:** `feature/agent-tools-foundation`, branched from `docs/agent-design`. Neither is pushed.
