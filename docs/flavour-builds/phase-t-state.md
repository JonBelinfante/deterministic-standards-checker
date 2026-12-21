# Phase T: state

Where the build of the agents and their tools is now. Overwritten as it moves; the history is in [phase-t-journal.md](phase-t-journal.md). The plan is [Phase T](../agents/README.md#phase-t-building-the-agents-and-tools).

**Now:** step 3 is done (17 December 2026). All 14 agents, their tools and their hooks are built. Agents 9, 10 and 11 were trialled; the others have not done real work.

**Next action:** none until Jon asks. The orchestrator's runbook is written ([build-flavour](../../.claude/skills/build-flavour/SKILL.md)) and has not run a build. Before a real flavour, recommended: a dry run of the whole chain on a throwaway flavour.

**Waiting on Jon:** nothing. The trial copy can be deleted when Jon says so.

| Step 1 | Status |
| --- | --- |
| `flavours.json`, `common.py`, `gate`, `report_check` | Done, commit `ea1d750d` |
| `golden_lint`, `golden_one`, `golden_freeze`, `rule_skeleton` | Done, commit `e0082712` |
| `rules_lint`, `mutate` | Done, commit `01f6c5c5` |
| `--root` on `gate`, `golden_lint`, `rules_lint` | Done |
| Hook `guard.py`: policies `clause-author`, `golden-protected`, `rule-implementer`, `verifier` | Done, tested, including in live agents |
| Agents 9, 10, 11 in `.claude/agents/` | Done, each smoke-tested in a fresh session |

| Later | Status |
| --- | --- |
| Step 2: trial on the Python DOC family | Done; bar 2 failed, loop accepted |
| Step 3: the remaining tools, hooks and agents | Done, 17 December 2026 |

**Blockers for the trial:** none. All were settled on 16 December 2026; what was learnt is in the journal.

**The trial's files** are in [phase-t-trial/](phase-t-trial/): `build_trial.py` rebuilds the copy from HEAD, `runbook.md` becomes the copy's `TRIAL.md`, and `score_trial.py TREE` answers pass bars 2 and 3 from this repository once the trial has finished. Before any agent runs, the copy's Python suite has exactly two failing tests (`test_every_file_passes_every_rule`, `test_the_stage_table_names_every_rule`); with the original DOC code dropped back in, every gate passes.

**`worktree.baseRef` is `head`** in `.claude/settings.json` (Jon, 17 December 2026), so agents' worktrees, and Jon's own `--worktree` sessions here, branch from the current commit.

**To remember for step 2:**

- No flavour has a `rules-approved.json`. Generate the trial copy's from `data/rules.json` before the clause author starts, and build `rules_lint` so that it works when the file is absent.
- The trial copy must still be a git repository, with one fresh commit of the stripped tree, or agent 10's worktree cannot be made. Accept workspace trust on it, or the hooks will not run.
- Other answer keys to move out of the trial copy: the DOC findings in `python/corpus/`, any DOC detection in the `docs` fixer, and DOC readings in the Python delivery plan. The corpus record can then be a second hidden check.
- The `mutate` result for the released DOC code is [phase-t-doc-baseline.json](phase-t-doc-baseline.json). It quotes that code, so it must not be in the trial copy.
- Check an implementer's worktree with `golden_freeze check MANIFEST --root WORKTREE`, run from the main checkout.
- While the DOC rules are stubs, the golden, corpus and comfort-snapshot tests fail and the rest of the Python suite passes. A stub reports "not applicable", which is what moves the snapshot.

**To remember for step 3:**

- `new_flavour` copies from Python, not Compose. A record for a flavour that is being started is read from `<folder>/docs/design/flavour-record.json` until the scaffolder adds it to `flavours.json`.

**For the first real flavour:**

- `gate FLAVOUR docs` is in the implementer's gate list and fails on a new skeleton: the copied `standard_docs` tool needs the standard with its generated rule tables. The delivery plan must make it work before the first rule family.
- There is no `py-import` target on a new skeleton. The copied `tools/import_family.py` runs, but reads a standard with Python's table markers and takes each rule's stage from Python's families. The delivery plan must adapt it before the first rule family.
- `tools/test_drift.py` compares only the four existing flavours, so it passes for a new one without comparing anything. Neither the scaffolder nor the release engineer is told to add the new flavour to it.

**Branch:** `feature/agent-tools-foundation`, branched from `docs/agent-design`. Neither is pushed.
