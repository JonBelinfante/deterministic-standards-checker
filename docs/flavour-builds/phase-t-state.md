# Phase T: state

Where the build of the agents and their tools is now. Overwritten as it moves; the history is in [phase-t-journal.md](phase-t-journal.md). The plan is [Phase T](../agents/README.md#phase-t-building-the-agents-and-tools).

**Now:** step 1. The tools and the hook are built.

**Next action:** settle the blockers for the trial listed below, then write agents 9, 10 and 11.

**Waiting on Jon:** nothing.

| Step 1 | Status |
|---|---|
| `flavours.json`, `common.py`, `gate`, `report_check` | Done, commit `ea1d750d` |
| `golden_lint`, `golden_one`, `golden_freeze`, `rule_skeleton` | Done, commit `e0082712` |
| `rules_lint`, `mutate` | Done, commit `01f6c5c5` |
| `--root` on `gate`, `golden_lint`, `rules_lint` | Done |
| Hook `guard.py`: policies `clause-author`, `golden-protected` | Done, tested; not yet tried in a live agent |
| Agents 9, 10, 11 in `.claude/agents/` | Not started |

| Later | Status |
|---|---|
| Step 2: trial on the Python DOC family | Not started |
| Step 3: the remaining tools, hooks and agents | Not started |

**Blockers for the trial:**

- **Worktrees start from `main`.** An agent with `isolation: worktree` is branched from the default branch, not the session's branch, so it would not see the frozen samples or the hook. In the trial copy, everything must be committed on that copy's `main`. For a real build on `build/<flavour>`, the orchestrator must make the worktree itself. Also confirm what `$CLAUDE_PROJECT_DIR` is for such an agent; the docs do not say.
- **`gate --root` runs the worktree's Makefile and tests,** which the implementer can edit. `golden_freeze save` should also hash the Makefile, the golden, clause and architecture tests, the flavour's `tools/`, `.claude/` and `tools/agent_tools/`.
- **The implementer can write to the main checkout** by absolute path, outside the protected folders. The orchestrator compares the main checkout's `git status` before and after each agent.
- **Clause lists are Python,** and the orchestrator runs them with `make py-clauses`, so what the clause author writes is executed. Check them for anything but data before running them.
- **The hook has not fired in a live agent.** Before the trial, have a clause author try to read rule code and an implementer try to edit a sample. Workspace trust must be accepted first. In the same test, see where the worktree is created: the hook's exception for `.claude/worktrees/` assumes that location.

**To remember for step 2:**

- No flavour has a `rules-approved.json`. Generate the trial copy's from `data/rules.json` before the clause author starts, and build `rules_lint` so that it works when the file is absent.
- The trial copy must still be a git repository, with one fresh commit of the stripped tree, or agent 10's worktree cannot be made. Accept workspace trust on it, or the hooks will not run.
- Other answer keys to move out of the trial copy: the DOC findings in `python/corpus/`, any DOC detection in the `docs` fixer, and DOC readings in the Python delivery plan. The corpus record can then be a second hidden check.
- The `mutate` result for the released DOC code is [phase-t-doc-baseline.json](phase-t-doc-baseline.json). It quotes that code, so it must not be in the trial copy.
- Check an implementer's worktree with `golden_freeze check MANIFEST --root WORKTREE`, run from the main checkout.
- While the DOC rules are stubs, the golden, corpus and comfort-snapshot tests fail and the rest of the Python suite passes. A stub reports "not applicable", which is what moves the snapshot.

**To remember for step 3:**

- `new_flavour` is specified to copy Compose by default. A new flavour needs Python's registry layout (family modules), which is what `rule_skeleton` supports.
- Python's `test_golden` and `test_clauses` fail on samples or clauses for a rule that is not built yet. The `new_flavour` templates of both must check against `rules-approved.json`, or early clause work breaks the suite.

**Branch:** `feature/agent-tools-foundation`, branched from `docs/agent-design`. Neither is pushed.
