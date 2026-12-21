# Markdown dry run: methodology review

18 December 2026. A review of how the Markdown flavour was built with the agents in `docs/agents/`, the runbook (`.claude/skills/build-flavour/SKILL.md`) and the tools in `tools/agent_tools/`. It is for Jon's decision. Nothing here has been changed yet.

## 1. What the dry run showed

**It worked.** One flavour went from research to a signed-off-ready definition of done, with 17 rules, 1,402 tests, 100 per cent coverage, a reproducible single file, a cmark comparison with no difference and a review on 134 held-back real files. The verifier stopped DIALECT once, for a real defect. The gates held at every step.

**It was long.**

| Measure | Figure | Source |
| --- | --- | --- |
| Elapsed time | About 27 hours, 17 December 11:06 to 18 December about 14:30, with one stop for the five-hour usage limit | `git log` |
| Commits on `build/markdown` | 103 since `main` | `git log` |
| Agent tokens, phases 0 to 4 | 1.26 million for eight runs recorded in the state file; later runs (parser, rules, verifiers, hardener) were not recorded | state file |
| Agent tokens, K-1 to V-3 | 714 thousand for ten runs, 28 thousand to 166 thousand each, plus one lost run | agent reports |
| Questions to Jon | About 20 readings and decisions, one at a time | state file |

The agents did the writing. The elapsed time was mostly orchestration: briefing, bringing work back, status rows, commits, and waiting for answers.

## 2. What was recorded, and what was not

- The "Methodology findings" table in the state file stopped after agent 6, the facts builder. Rule implementers, verifiers, the hardener, the corpus author, the release engineer and the dod-auditor have no rows.
- Snags 2, 4, 5 and 7 in that file are still "not fixed".
- The runbook says to save each agent's report as `.agent/reports/TASK.json` and run `report_check`. In this session the reports were read from the hand-back message and **`report_check` was not run on any of them**. The orchestrating checks were the gates.
- `.agent/takeback.py` already does the right job: it checks a report and its gates, then copies the files back. It is git-ignored and has a path to an earlier session's output folder written into it, so it could not be used.
- The hardener agent was not used for A-5. The checks and the survivor explanation were done by the orchestrator.

## 3. Findings

### 3.1 Tools that exist and were not used, or not used as designed

| Tool | What happened | Cost |
| --- | --- | --- |
| `report_check` | Not run on any report in phases K to V | Reports of unknown form were accepted by eye |
| `.agent/takeback.py` | Not usable: hard-coded session path, not committed | Seven manual copy-backs, one failed `git apply` on the Makefile |
| Hardener agent | Skipped for A-5 | Survivors were explained by the orchestrator, not an independent agent |
| `touchpoints` | Run only by the B-4 agent | The missing CHANGELOG 0.1.0 heading and missing Makefile targets were found late, in B-3 and B-4, not at the scaffold |
| `plan_lint` before each phase | Run once, not before each phase | No harm found, but the runbook step was skipped |
| `golden_freeze check` | Run only at the end | It then showed drift from three added samples and from later tool files: the freeze lists harness files from git, so it drifts as soon as anything else changes |
| `tools/t.py` (CLAUDE.md: use `tools/` first) | Not used; `gate` was used | Neutral, since `gate` reports failures only |

### 3.2 Manual steps that should be tools

1. **Briefing.** `brief` writes `.agent/briefs/TASK.md`, but a worktree agent cannot read it (the file is git-ignored), so the whole brief, about 4 KB of which 3 KB is identical boilerplate, was pasted into each of 8 launch prompts. The orchestrator's extra lines were also written by hand each time.
2. **Choosing gates.** The agent-to-gates table is prose in SKILL.md. `brief --gate` takes one quoted string, which the orchestrator got wrong once. The brief for A-2 named a `run` gate that does not exist for Markdown.
3. **Status rows.** 13 hand-appended `| TASK | date |` lines, and `brief` refuses a task whose dependencies lack one, which blocked A-1 and A-2 until K-1 and K-2 had rows.
4. **Bringing work back.** Check `git status`, check the base did not move, copy the listed files, apply diffs for shared files, rerun gates, commit. Done by hand seven times.
5. **Merging shared files.** `Makefile` was edited by A-1, A-2, B-3 and B-5, each in a worktree. Instructions to touch one target only did not prevent a failed patch.
6. **Real-file review (V-2).** The orchestrator wrote two throwaway scripts: one listing each finding with its source line, one comparing four rules against an independent line check. These are the tool the plan row implies and should be committed.
7. **Stale documents.** The dod-auditor found five stale documents by reading. `dod_evidence` finds a missing test file only for the definition of done. The test strategy cited three tests that never existed.
8. **State and journal.** Written by hand after each task. The phase, next action and waiting items are derivable from the plan's Status table and a list of open decisions.
9. **Checkpoint commits.** One per task, with a message and trailer by hand.

### 3.3 Rework by design, not by agents

- **Release files were ported, not built.** The B-1, B-2 and B-3 agents mostly renamed the Python flavour's build, workflow and release tools (B-1 found `build_zipapp.py` already scaffolded, so it wrote only tests). `tools/test_drift.py` enforces that the six release modules equal Python's. They are a copy by definition, so an agent is a slow way to make them.
- **The scaffold was too thin.** The skeleton lacked the Makefile targets `py-release`, `bump`, `versions`, `release`, `ship-release` and `plugin-install`, the 0.1.0 CHANGELOG heading, `release_common.py` and the plugin skeleton. B-3, B-4 and B-5 each added their part, and four tasks edited one Makefile.
- **Small tasks cost a fixed overhead.** Each agent run pays for a 4 KB brief, a read of `CLAUDE.md` and the plan, and a report. B-1 (28 thousand tokens) and B-2 (31 thousand) produced one test file and one workflow.
- **Phase K is two tasks and two agents** for 41 short files. K-2 was lost once to the session ending: the first run left nothing on disk and had to be restarted from nothing.
- **Mechanical tasks as agents.** V-1 was a command and a SHA-256 pin. B-6 was a Makefile target. Both ended up done by the orchestrator, which is right, but the plan lists them as agent tasks.

### 3.4 Guards and friction

- The guard hook blocked a B-4 shell command containing the word `release` and a B-5 command naming the plugin installer. Both agents worked around it with other tools. The guard matches on words, not on what the command would do.
- The dod-auditor stopped twice with its own background work running, took about 15 minutes, and used Bash for reading beyond its brief. `dod_evidence` runs `make py-release` and takes over two minutes, so a foreground call times out.
- Agents launched in the background die with the session. Nothing records which agents are running, so after a restart the orchestrator had to inspect the disk to find out.
- Nothing in the process says when a document's header or status should change. The test strategy, the plan and the state file all kept "proposal" or "phase 1 to 3" wording to the end.

### 3.5 Questions to Jon

About 20 readings and decisions were asked one at a time, each with a recommendation, as `CLAUDE.md` requires. Clause authors raised them in bursts. Most were answered as recommended. That is Jon's policy to keep or change, so it is listed under decisions, not as a defect.

## 4. Recommendations

Effort: S is under an hour, M about half a day, L a day or more. Saving is a judgement from this build, not a measurement.

| # | Change | Effort | What it saves |
| --- | --- | --- | --- |
| 1 | **Commit a `takeback` tool** from `.agent/takeback.py`: find the agent's report from its id, run `report_check`, run its gates, check the base commit, copy `files_changed`, apply a diff for any file another task also changed, write the status row, and make the checkpoint commit | M | The seven manual copy-backs, the Makefile failure, the skipped `report_check`, the hand-written commits |
| 2 | **Let agents read their brief by path.** Allow `guard.py` to read `.agent/briefs/TASK.md` in the main checkout, and let `brief` take `--extra "line"` for the orchestrator's lines. A launch prompt then has one sentence | S | About 3 KB of pasted boilerplate per launch, and the chance of pasting a stale brief |
| 3 | **Move the shared "Never" list into the agent definitions** (or one include), and keep briefs to the task | S | Brief size, and drift between agents |
| 4 | **Make the agent-to-gates table data** (`agents.json`) that `brief` uses as the default for `--gate`, and make `gate` refuse an unknown gate before running | S | The wrong `run` gate in A-2 and the quoting mistake |
| 5 | **Add `plan status add TASK`** to write a status row after checking the task's gate evidence, and `plan ready` to list tasks whose dependencies are done and whose files do not overlap | S | 13 hand edits, and the parallel batching decisions |
| 6 | **Make the scaffold complete.** `new_flavour` should create every Makefile target the Python flavour has, the CHANGELOG 0.1.0 heading, `release_common.py`, the release tools with name substitutions, the workflows and the plugin skeleton, then run `test_drift` | M to L | B-1 to B-3 and B-5 shrink to adapt and test; the Makefile conflicts go away; four agent runs become one or none |
| 7 | **Commit the real-file review as a tool:** `real_files_review` runs the built file on the held-back set, groups findings by rule and cause, prints the source line, and runs the independent line checks | M | Most of V-2's orchestrator time, and a repeatable validation |
| 8 | **Check document claims.** Extend `dod_evidence` (or add `doc_check`) so every test, file or command named in the strategy, plan, design and state exists, and so a header saying "proposal" or "nothing built" fails once the Status table is complete | M | The five stale documents, found now by an agent |
| 9 | **Generate the state file's phase, next action and waiting list** from the Status table and a small `open-items.json`; keep the journal by hand | S | The state file going stale |
| 10 | **Run `touchpoints` and `bump_version --check` as a gate at the scaffold** and again at the end of each phase | S | The CHANGELOG and Makefile gaps found late |
| 11 | **Fix the guard hook** to match what a command does, not words in it, and add a test of harmless commands containing `release`, `push` or `install` | S to M | Agent turns spent on workarounds |
| 12 | **Record launched agent ids in the state file** and add one line to the runbook for resuming or restarting after a session ends | S | The lost K-2 run |
| 13 | **Run `dod_evidence` in the background and cache its results**, or let it take `--skip-slow` and reuse the last `py-release` result | S | The 2-minute foreground timeout, and the auditor's repeated runs |
| 14 | **Merge small tasks in the plan** (for example A-1 with A-2, B-1 with B-2, K-1 with K-2), and have `plan_lint` warn when a task row is only a command | S | Per-agent fixed overhead |
| 15 | **Keep the freeze, but say what it is for.** Take it per family after the commit, verify it once at the verifier, and then drop it. Do not re-check it at the end | S | The false drift report |
| 16 | **Use the hardener agent in A-5**, or remove it from the runbook | S | The untested agent |

Together, items 1, 2, 5 and 6 remove most of the orchestration work in this build, and 6 removes the most agent work.

## 5. What this review did not do

- It did not measure active time. The 27 hours is elapsed time, and includes a usage-limit stop and waiting for Jon.
- It did not total tokens for the parser, rule, verifier and hardener runs, because they were not recorded.
- It did not test any change. Each recommendation should be tried on the next flavour, and the findings table kept for that run.
- It did not assess agent quality, such as how often a report needed correcting. The only recorded rework rounds are in the state file's early rows.

## 6. Decisions for Jon

1. Which of items 1 to 16 to build now, and which to leave until the next flavour. The suggested set is 1, 2, 4, 5, 6 and 11.
2. Whether to keep the one-question-at-a-time rule for readings, or allow a batched reading sheet with recommendations for each family.
3. Whether tooling changes go on a separate branch from `build/markdown`, as the state file says (cherry-pickable commits on their own).
