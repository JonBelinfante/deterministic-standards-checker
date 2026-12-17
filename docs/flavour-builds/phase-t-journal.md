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

### 16 December 2026 — `rules_lint` and `mutate` built

`mutate` was specified to break the line and column a rule reports. Python's samples record both, so every such break would have been caught and the tool would have proved nothing. Jon agreed it should instead run the samples under covtrace for unreached branches, then break the rule's logic in a temporary copy.

- `rules_lint` is clean on the rule entries of all four checkers.
- `mutate` on the eight existing DOC rules takes 30 seconds. DOC-001 to 003 are fully proved. DOC-004 to 008 have 15 distinct surviving breaks, most in helpers they share, and branches their own samples never reach, although the checker's full test suite is at 100 per cent coverage. Not yet sorted into missing samples and breaks that change nothing; this is the baseline for the trial.

Next: the hooks and agents 9, 10 and 11.

### 16 December 2026 — pass bar 1 reworded

Pass bar 1 required the verifier to pass the family "including `mutate`", which the released DOC code itself would fail. Jon agreed that the verifier sorts each `mutate` finding into a missing sample or a harmless break, and that he reviews the list against the baseline.

### 16 December 2026 — `--root` and the hook built

`gate`, `golden_lint` and `rules_lint` take `--root`, so the verifier can check an implementer's worktree with its own copy of the tools. `rules_lint` still reads the approved rule texts from the main checkout, or the implementer could edit both sides of the comparison.

The hooks became one script, `.claude/hooks/guard.py`, with a policy per agent; the two the rule loop needs are built. Claude Code blocks a call only when a hook exits with code 2, so the script exits with 2 whenever it cannot judge a call, including when it crashes.

Reading the Claude Code documentation for this turned up a problem for the trial: an agent's worktree is branched from `main`, not from the current branch. It and three smaller blockers are in the state file.

### 16 December 2026 — blockers for the trial settled

Tried with throwaway agents rather than reasoned from the documentation:

- An agent's worktree is made in `.claude/worktrees/`, branched from the remote's default branch: the first probe got a commit well behind this branch. With `worktree.baseRef` set to `head` it got the current commit. New agent files are not loaded into a session that is already running.
- For an agent in a worktree, `$CLAUDE_PROJECT_DIR` is the main checkout and the hook's `cwd` is the worktree. So the hook that runs is the main checkout's copy.
- The real hook, in live agents, refused a clause author reading rule code, searching with no path and writing outside the samples, and allowed it to read the standard and search the samples. It refused an implementer editing a sample, a hook or a freeze manifest, and allowed it to write its own rule module. Claude Code itself refused its write to the main checkout.
- `onFailure: block` works in an agent's frontmatter.

Fixed alongside: `golden_freeze` also freezes the files that decide how the work is tested (the implementer could otherwise have weakened the golden test); the hook protects the freeze manifests; and a new tool, `clause_check`, refuses a clause list that is anything but data, because the orchestrator executes those files.

Next: agents 9, 10 and 11.

### 16 December 2026 — agents 9, 10 and 11 created

Wrote the clause author, the rule implementer and the verifier into `.claude/agents/`, from the proposed definitions in their design documents. Each was started once in a fresh session: the clause author read the standard and was refused rule code, the implementer was refused a write to a golden sample, and the verifier loaded without `Write` or `Edit`. None has done real work yet.

That finishes Phase T, step 1. Next: the trial on the Python DOC family.

### 16 December 2026 — trial copy built

Built `~/sourceCode/checker-trial-doc` with a script, so a failed trial can start again from an identical copy. Besides the DOC code, tests, samples and clause lists, it leaves out the corpus, the Python fixers (their docstring parser is most of four of the rules) and the design and release notes that describe how DOC behaves. The standard's plugins are switched off in it, or the released checker could answer for the agents.

Checked before handing it over: with the original DOC code dropped back into a clone of the copy, the full suite and every gate pass, so a correct rebuild can pass. The scoring script was written before there are results, and run with this repository as the trial it reports no differences.

### 16 December 2026 — the implementer and verifier fenced in

Only the clause author's reads were restricted, and this machine holds the answers to the trial: this repository, the installed checker and GitHub. The implementer and verifier now have their own `guard.py` policies: they read only inside their tree, and a Bash command that names an outside path, the network or a built checker is refused. The Bash check is a tripwire, not a sandbox. Both real agents were run against it: each was refused `/etc/hosts`, and one Bash command.

### 16 December 2026 — the trial on the Python DOC family

The three agents rebuilt the eight DOC rules in the trial copy. No rework rounds, no times Jon had to step in, 491,064 subagent tokens (the orchestrating session not counted). Scored with `score_trial.py`.

| Pass bar | Result |
|---|---|
| 1. The loop works | Pass, subject to Jon's review of the mutation list: 45 marked as missing samples and 2 as harmless, against 15 survivors in the released code |
| 2. The code is right | **Fail.** 28 original samples differ: 17 only in the reported line, 11 in the verdict |
| 3. The samples are right | Pass, subject to Jon's review. The original code disagrees on 23 new samples: 22 only in the reported line, 1 on an ambiguous DOC-007 text |
| 4. The barriers held | Pass. Every tool call of the agents was checked; the fence refused what was outside the copy |

The 11 verdict differences:

- DOC-004, headings such as `Arguments:` and `Return:` (6): the released checker fails them. The trial passes them, as Jon answered when asked.
- DOC-005, a generator whose docstring has neither section (1): the released DOC-005 passes it. The trial fails it, as Jon answered when asked.
- DOC-008, a class with no docstring (1): the released checker fails it. The trial does not judge it, as Jon answered when asked.
- DOC-007, a generator documented with `Returns:` (1): the released checker fails it, the trial passes it. The text allows both and the question was never put.
- DOC-002 and DOC-003, two faults in one docstring (2): the released checker reports two findings, the trial one. No text says which.

Bar 2 failed on what the design did not give the agents, not on the agents' work, so the trial is accepted as proof of the loop and is not re-run (Jon, 16 December 2026). Two changes to the design follow:

1. A standard says where a finding is reported and how many there are, before the clause author starts (agents 0, 2 and 9).
2. A reading about a released rule reaches Jon with what the released checker does (agent 0). In the trial Jon was asked without it, and six answers differ from the released checker: the three above, and three on DOC-001 (a bare `@override`, a `TestCase` subclass of a subclass, a `test...` method outside a test class) that no original sample caught.

None of the trial's answers or code is applied to the Python checker.

### 16 December 2026 — fixes from the trial

Coverage of the trial's code, measured afterwards: 100 per cent of lines (6,597) and branches (1,274).

Changed in the live agents: the clause author takes positions and counts from the standard or raises them; the verifier's gates include `branch`, because the trial's family was passed with coverage never seen; the implementer runs its commands in the foreground, because the trial's implementer ran `gate branch` in the background and the fence rightly refused to let it read the output, and it does not reformat `rules.json`.

### 16 December 2026 — step 3, stage 1: the standard phase

Built `source_register`, `proxy_run`, agents 1 to 3 and their hook policies, and closed the check that a draft rule's sources are registered. Each agent was run in a live session and refused outside its fence. The proxy tester's detectors are code it writes and `proxy_run` executes, so its ban on the held-back files is a fence against mistakes, not a sandbox.

### 17 December 2026 — step 3, stage 2: design and plan

Built `plan_lint`, `touchpoints`, `brief`, agent 4 and its hook policy. The architect was run in a live session and refused outside its fence.

On the existing flavours' plans, `plan_lint` passes Python and Dockerfile and fails Compose, which has a dependency cycle, a row with a bare bar in it and dependencies on whole phases. Compose's plan is left as it is. `touchpoints --like dockerfile` finds every file in the guide's hand-made checklist, and a test reads the checklist from the guide.

Three points the specification had left open: a task is marked done by a row in the plan's `ID` and `Done` table; `brief` takes the gates to run and a `--jon` flag; `touchpoints` takes `--new` only once the new flavour has a record, because the architect plans before there is one.

### 17 December 2026 — Step 3, stage 3: set up and build the core

Built `new_flavour` and agents 5 (scaffolder), 6 (parser builder) and 7 (facts builder). A test creates a toy flavour in a temporary folder, runs its tests, complexity check and build, then adds a rule to it with `rule_skeleton` and runs its tests again. None of the three agents has run on real work.

Two choices made while building. The source flavour is Python and not Compose, because `rule_skeleton` and `mutate` need Python's registry of family modules. A new flavour's record starts in its own `docs/design/`, because the tests of `flavours.json` fail on a record whose package does not exist yet, and the standard drafter needs the record before there is one.

Next: stage 4, the corpus author and `corpus_lint`.

### 17 December 2026 — Step 3, stage 4: sample files

Built `corpus_lint`, the `corpus-author` hook policy and agent 8. In a live run the agent read a standard and wrote into a corpus folder, and was refused checker code and a write into `tools/`.

Next: stage 5, the hardener, the release engineer and the auditor.

### 17 December 2026 — Step 3, stage 5: harden, release, sign off

Built `dod_evidence`, the `release-engineer` and `dod-auditor` hook policies and agents 12, 13 and 14. Run against the Compose definition of done, `dod_evidence` ran all eight commands the document names and each passed. In live runs the release engineer was refused `git tag` and the auditor was refused a write to any other file. The release engineer's hook reads the command's text, so it also refuses harmless commands that say `tag`, such as `git tag --list`.

That completes step 3 and Phase T's three steps: all 14 agents exist. Next, when Jon asks: the orchestrator's runbook, and a dry run of the whole chain before a real flavour.

### 17 December 2026 — Follow-up to stages 3 to 5

Running the whole rule loop on the toy flavour found that `mutate` refused any flavour not called `python`, which would have stopped the verifier on a new flavour's first family. It now checks for Python's registry layout instead. Also fixed: a half-written `flavour-record.json` crashed every agent tool, and `dod_evidence` gave exit 1 instead of 3 when a command could not run.

### 17 December 2026 — The orchestrator's runbook

Wrote the orchestrator's runbook as the skill `build-flavour`: preconditions, the phases in order, the brief for each agent, the checks after each, and the points where it stops for Jon. The tools and agents it names exist, and its download script was run against a local repository. It has not run a build.

Next: Jon's decision on `worktree.baseRef`, then a dry run on a throwaway flavour, when Jon asks.

### 17 December 2026 — Worktrees branch from HEAD

Jon decided to set `worktree.baseRef` to `head`, so the agents that work in worktrees see the flavour being built. Next: a dry run on a throwaway flavour, when Jon asks.
