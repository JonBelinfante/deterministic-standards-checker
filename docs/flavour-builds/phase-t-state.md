# Phase T: state

Where the build of the agents and their tools is now. Overwritten as it moves; the history is in [phase-t-journal.md](phase-t-journal.md). The plan is [Phase T](../agents/README.md#phase-t-building-the-agents-and-tools).

**Now:** step 1. The rule-loop tools are built.

**Next action:** build `rules_lint`, then `mutate`.

**Waiting on Jon:** nothing. Decided 16 December 2026: `mutate` first runs a rule's golden samples under covtrace for unreached branches, then breaks the rule's logic in a temporary copy.

| Step 1 | Status |
|---|---|
| `flavours.json`, `common.py`, `gate`, `report_check` | Done, commit `ea1d750d` |
| `golden_lint`, `golden_one`, `golden_freeze`, `rule_skeleton` | Done |
| `rules_lint`, `mutate` | Not started |
| Hooks `read_only_allowed.py`, `golden_only.py`, `guard_golden.py` | Not started |
| Agents 9, 10, 11 in `.claude/agents/` | Not started |

| Later | Status |
|---|---|
| Step 2: trial on the Python DOC family | Not started |
| Step 3: the remaining tools, hooks and agents | Not started |

**To remember for step 2:**

- No flavour has a `rules-approved.json`. Generate the trial copy's from `data/rules.json` before the clause author starts, and build `rules_lint` so that it works when the file is absent.
- The trial copy must still be a git repository, with one fresh commit of the stripped tree, or agent 10's worktree cannot be made. Accept workspace trust on it, or the hooks will not run.
- Other answer keys to move out of the trial copy: the DOC findings in `python/corpus/`, any DOC detection in the `docs` fixer, and DOC readings in the Python delivery plan. The corpus record can then be a second hidden check.
- Check an implementer's worktree with `golden_freeze check MANIFEST --root WORKTREE`, run from the main checkout.
- While the DOC rules are stubs, the golden, corpus and comfort-snapshot tests fail and the rest of the Python suite passes. A stub reports "not applicable", which is what moves the snapshot.

**To remember for step 3:**

- `new_flavour` is specified to copy Compose by default. A new flavour needs Python's registry layout (family modules), which is what `rule_skeleton` supports.
- Python's `test_golden` and `test_clauses` fail on samples or clauses for a rule that is not built yet. The `new_flavour` templates of both must check against `rules-approved.json`, or early clause work breaks the suite.

**Branch:** `feature/agent-tools-foundation`, branched from `docs/agent-design`. Neither is pushed.
