# Phase T: journal

How the build of the agents and their tools got here. Append-only, newest entry last. Where it is now: [phase-t-state.md](phase-t-state.md).

### 16 December 2026 — design approved

We went through ten weaknesses in the draft design for the agents that will build new checker flavours, and fixed each in the documents. The main changes: the clause and corpus authors can read only an allowlist of files; the orchestrator makes checkpoint commits on a local build branch; approved rule texts live in `rules-approved.json` so the clause author can start before any code exists; and every build keeps a state file and a journal. Jon approved the design and the tools specification. Commit `9ca34dd8`.

Next: Phase T, step 1.

### 16 December 2026 — foundation built

Built `flavours.json`, `common.py`, `gate` and `report_check`. All nine gates pass on the Compose checker and give identical output over two runs, and `gate` named the rule when a sample was broken in a throwaway copy. Coverage of the tools is 100 per cent and CI enforces it. No file in the Compose checker changed. Commit `ea1d750d`.

Next: the rule-loop tools.

### 16 December 2026 — trial moved from Compose to Python

Compose's golden samples record only whether a rule fires, not the line and column, so a trial there could not check that rebuilt rules report in the right place. Jon chose to run the trial on Python instead, because future flavours will be programming languages. The family is DOC: 8 rules, 106 samples, one module. `gate` already works on Python unchanged.

Next: `golden_lint`, `golden_one`, `golden_freeze` and `rule_skeleton`.

### 16 December 2026 — rule-loop tools built

Built `golden_lint`, `golden_one`, `golden_freeze` and `rule_skeleton`, and tested each against the real checkers.

- `golden_lint` is clean on all 189 Python and all 177 Bash rules. Running it showed the spec was wrong to require a `# python-kind:` line in every sample: some leave it out on purpose. That check was removed.
- `golden_one` agrees with the existing tests on all 448 rules it can judge across the four checkers. It declines the 13 Bash rules that apply only to some script sizes, as the spec expected.
- `golden_freeze` caught a sample edited after it was frozen.
- `rule_skeleton` recreated all eight DOC rules as stubs in a throwaway copy of Python, and the architecture and registry tests still passed. It supports Python's registry layout only; the other three checkers register rules differently and it refuses them.

A review before committing found two faults, both fixed: `golden_freeze check` could not check an agent's worktree (it now takes `--root`), and a module written by `rule_skeleton` failed the house import-grouping rule. With the DOC rules replaced by registered stubs, the full Python suite now fails only on the golden, corpus and comfort-snapshot tests, as it should.

Coverage of the tools is still 100 per cent. No file in the Python or Compose checker changed.

Next: `rules_lint` and `mutate`, the last two tools before the hooks and the three agents.
