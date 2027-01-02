# Build process retrospective: design

Draft of 31 December 2026, for Jon's decision. It answers three charges made against the build agents: they are inefficient, they do too little in parallel, and they are a black box while they run. It covers the build tooling and the orchestration only. The checkers' verdicts stay deterministic and single-process, and nothing here changes a rule, a sample or a standard.

Retrospective items 4 to 8 and 10 in `java-remaining-work.md` are the detailed points. Item 13 there is the summary. This page turns them into one plan.

## What the evidence shows

The journals record what was done, not how long each agent ran. The only clock is the commit time, so the figures below are calendar time between commits, which includes every wait for Jon.

| Fact | Source | What it says |
| --- | --- | --- |
| 422 Java commits in 11 days (21 to 31 December) | `git log` | Calendar time for 0.1.0 was about 9 days, and 0.2.0 took about 1.5 more. |
| Rule families (R-1 to R-36) ran from 23 December 10:29 to 28 December 16:36 | commit times | About 5 calendar days, with overnight gaps. The commits are 23 and 24 December for 211 of the 422. |
| Verifier rounds took 47 minutes (round 3) and 105 minutes (round 4) | retro item 6 | The same suite of about 3,900 tests was paid for in the `test` gate and again in the branch gate. |
| 6 of 11 merged families passed verification at round 1 with no second round; 2 failed at round 1 | `java-state.md` | Most families are cheap. The cost sits in a few families that need several rounds (LAMBDA-A needed three). |
| 126 distinct readings (Q numbers) were put to Jon | `java-state.md` | Each is a stop. The agents were idle whenever the next step needed one. |
| Mutation testing found about 45 missing samples in four rounds | retro item 8 | Each one cost a clause-author round, a freeze and a verifier round. |

### Measured on 1 January 2027

The agents' own transcripts (375 subagent runs, 21 to 31 December) give the time for each agent, split into the agent's own turns, its tool calls, and idle time (more than 30 minutes with no event, when the agent was paused and waiting to be resumed). The analysis scripts are not kept in the repository.

| Role | Runs | Agent hours | Tool hours | Idle hours |
| --- | --- | --- | --- | --- |
| clause-author | 56 | 12.6 | 3.5 | 174.4 |
| rule-implementer | 47 | 8.2 | 5.7 | 51.4 |
| hardener | 16 | 2.4 | 8.7 | 5.3 |
| verifier | 51 | 1.9 | 6.4 | 10.1 |
| standard-drafter | 27 | 4.1 | 0.7 | 29.9 |
| all roles | 375 | 37.3 | 29.8 | 299.3 |

What this changes in the charges:

- **The largest cost is waiting, not running.** Agents were running for about 67 hours and idle for about 299. Most idle time is an agent paused until the orchestrator or Jon answers (the clause author alone, 174 hours). This is the black-box charge, stated in hours: while an agent is paused nobody can see why, or what it waits for.
- **The verifier is a bottleneck on the critical path, not in total hours.** 51 runs took 8.3 active hours: a median of 5 minutes, and a 90th percentile of 28. The three longest runs (73, 47 and 34 minutes) were the 0.2.0 rounds on 31 December. Each was followed by a change, then another round, so they set the pace even though they are few.
- **Of the verifier's tool time, 45 per cent was waiting on a poll.** 81 `sleep N; cat output` calls took 3.0 of its 6.6 tool hours (133 seconds each). The verifier started work in the background and polled for it. `gate` took 1.75 hours in 83 calls, and `mutate` 1.28 hours in 115 calls (40 seconds each).
- **Mutation is cheap when it does not hang.** `mutate` took 12 seconds for JAV-ERR-004 (60 mutants) and 5 seconds for JAV-IMM-006 (23 mutants), about 0.2 seconds a mutant. The cost is the rule that loops: the limit is 600 seconds for each sample run, so one looping mutant costs up to 10 minutes.
- **The duplicate test gates are a small part.** The `test` gate (54 s), the `golden` gate (15 s) and the `architecture` gate (1 s) are run again by the branch gate. The branch gate is 405 seconds, because the tests run under the coverage trace, about 7.5 times slower than plain. Dropping the three separate gates saves about 70 seconds of about 8 minutes. The larger saving is not running the branch gate at all after a change that touches no code (a round for a sample or a text), which the verifier cannot tell today.
- **Some tool calls wait for permission.** Many `Write` and `Edit` calls by the clause author and the standard-drafter show 15-minute waits (for example six writes at 14.8 minutes). The cause is probably a permission prompt that nobody answered. Nothing records it. This is an observability gap, and it is cheap to close with the event log: a `wait` event when a tool call has no result for 2 minutes.

The existing hook `.claude/hooks/log_tools.py` writes `.agent/progress/tools.log` after a command finishes. It has no start, so a long command is invisible until it is over. The event log adds the start.

Limits of this evidence: there are no timings per agent or per step, so the split between agent running time, tool running time and waiting for Jon is not known. The first deliverable of this design is to measure it (step 1 below). The three charges are plausible from the evidence, and none of them is measured yet.

## The three charges

### 1. Inefficient

- **Work repeated by design.** The `test` gate and the branch gate run the same tests. A round after a small fix runs every gate again. A verifier round re-runs mutation on rules the fix did not touch.
- **Defects found late.** Missing samples are found by the verifier's mutation run, after the clause author has handed over, so each survivor costs a full round trip.
- **Hand-offs made by the orchestrator.** An agent's shell cannot run some of the checks it is asked to run, so the orchestrator ran them for it each time (retro item 10).
- **Hangs.** One `mutate` run had no time limit and looped for 14 minutes on a mutant that made the checker loop for ever (item 4).

### 2. Not parallel enough

- Up to four rule families can run at once, but merging is one at a time, and the gates, the mutation run and the test modules each run in one process (item 7).
- An agent must run every command in the foreground (`docs/agents/shared-rules.md`), so it cannot overlap two long steps of its own.
- The dependency between steps is written down in the runbook as an order, not as a graph, so a step that could start early waits for habit rather than for an input.

### 3. A black box

- The orchestrator waits for each agent's final JSON report. An agent does keep a progress file (`progress init` and `progress done`), but nothing shows those files to Jon or to the orchestrator while it runs.
- The hooks refuse an agent's read of a background task's output, so the verifier lost the branch gate's result in round 4 (item 5).
- The long tools (`gate`, `mutate`, `dod_evidence`) print once, at the end.
- Nothing raises a stall. An agent that is stuck and an agent that is thinking look the same.

## Design

Three rules govern every change below. Each is a tool or runbook change, made in its own commit (CLAUDE.md, working agreements). None adds a setting to a checker. Output that a later step reads stays byte-identical whatever the worker count.

### A. Observability first

It costs least, and the other two changes need it to be judged.

1. **One event log per build.** `.agent/events.jsonl`, append-only, one JSON object per line: time (UTC), task, role, event (`start`, `step`, `tool-start`, `tool-end`, `wait`, `stop`), step name and result. The existing `progress` tool writes a line on each `progress done`. The long tools write a line per phase, for `mutate` one per mutant with its number out of the total. The log holds the build's own timing, so it is not part of any verdict and is never read by a checker.
2. **One status command.** `python3 -B -m tools.agent_tools.status` prints, for each running task: role, current step, time since the last event, the last line and the worktree. It reads the log only, so it is safe to call at any time and from an agent. It answers "what is running, and is it alive" without waiting for a report.
3. **A stall rule.** A task with no event for N minutes (start with 10, long `mutate` steps excepted, because they write one line per mutant) is shown as `STALLED` by `status`. The orchestrator checks `status` at each hand-over and whenever Jon asks. No automatic kill, only a visible state.
4. **Timing by construction.** `tool-start` and `tool-end` give every gate and every round a duration. A summary (`status --summary`) sums time by role and by tool, which settles charge 1 with data instead of belief.
5. **Time limits.** Each sample run in `mutate` gets a wall-clock limit of ten times the plain run of the samples (at least 10 seconds), not the 600 seconds it has now. A timeout counts as a caught mutant, the child process is killed and the mutant is listed (item 4).
6. **A `wait` event.** A tool call with no result after 2 minutes writes a `wait` event with the tool's name, so that a permission prompt nobody answered is visible (the transcripts show waits of 15 minutes). This needs a hook, so it is a separate change.
7. **No polling by the verifier.** Give the verifier a tool that runs a long step in the foreground with a time limit and writes progress lines, so it does not start background work and poll it (45 per cent of its tool time).

### B. Stop paying twice

1. **Tests once.** Take the pass or fail of the tests from the coverage run and drop the separate `test`, `golden` and `architecture` gates where the branch gate already ran them (item 6). This saves about 70 seconds of 8 minutes (measured). Also skip the branch gate after a change that touches no code, which saves the 405 seconds.
2. **Scoped verification.** The verifier accepts named rules, named gates and named mutants. After a small fix, the orchestrator names what the fix touched. A full run stays the rule before a merge and before a release.
3. **Survivors found before hand-over.** The clause author runs `tools.agent_tools.mutants` (the list of mutants, which runs nothing) against its samples before it hands over (item 8). This moves most of the survivors from the verifier's round to the author's.
4. **Checks the agent cannot run.** For each role, list the checks it is asked to run and whether its hooks allow them. Where they do not, allow the command or move the check to a tool that the orchestrator runs once, in one call (item 10).

### C. More in parallel

Only after A gives timings.

1. **Workers for the independent steps.** `mutate` runs the mutants of one rule in a fixed number of workers, each in its own copy of the sources. The independent gates (architecture, complexity, corpus) run together. Results are sorted, so the report is byte-identical for any worker count. A test proves it by running with one worker and with four.
2. **Overlapping agents.** While the verifier checks family A, the implementer starts family B (the runbook already allows four). Merging stays one at a time, because it changes shared files.
3. **A step graph.** Write each role's steps with their inputs in `roles.json`, so the orchestrator can see which step can start now. Start with the verifier and the implementer.
4. **Background commands for an agent.** The ban on background commands exists because the agent cannot read a background task's output. If the event log carries the output's summary line, an agent can start a long step and read its state from the log. Decide this after A is in use, not before.

## Order of work

| Step | What | Why first | Size |
| --- | --- | --- | --- |
| 1 | The event log, `status`, and timing on the existing tools (A1 to A4). **Built on 1 January 2027** for `gate`, `mutate` and `progress` (`events.py`, `status.py`, 25 tests). Since then: every event is also copied to `.agent/history.jsonl` in the main checkout, so it outlives a worktree, and `report` splits the transcripts into model, tool and idle time by agent role (14 tests). Then, on 1 January 2027: the hook `call_trace.py` logs every command, change and agent call and every permission prompt (`wait`); `status --recent`; `gate` reports its seconds, a slowdown note and its slowest classes (A6 and the slowest-tests output). | Measures the three charges. Everything after is judged by it. | Small. |
| 2 | Time limit per mutant (A5). **Built on 1 January 2027**: ten times the plain run, at least 10 seconds, a timeout counts as caught. | A hang cost 14 minutes and leaves orphan processes. | Small. |
| 3 | Tests once, scoped verification (B1, B2). **Built on 1 January 2027** as `gate --tests-once` (the `test` gate is read from the branch run: 3,981 tests) and `gate --since REF` (no code change since REF: `test` and `branch` report `skipped`). The full six-gate run on Java takes 245 s, against 480 s at the start of the day. | The largest measured waste (rounds of 47 and 105 minutes). | Medium. |
| 4 | Survivors before hand-over, agent hooks (B3, B4). **Built on 1 January 2027**: the rule implementer runs `mutate --jobs 4` after its gate and raises the samples that are missing (the clause author has no code to mutate, so the implementer is the earliest role that can). `test_role_hooks` runs every required command of every role through the role's own hook. | Removes rounds, not minutes. | Small. |
| 5 | Workers for `mutate` and the gates (C1). **Built on 1 January 2027** as `--jobs`. `mutate` on 12 rules: 153 s to 50 s. `gate` with six gates: about 480 s to 424 s, because the branch gate alone is about 400 s. | The branch gate needs its slow test class split before more workers help. | Medium. |
| 6 | Overlapping agents, step graph, background commands (C2 to C4). **Decided on 1 January 2027.** C2: the runbook allows the implementer to start family B while the verifier checks A, merging one at a time (`00-orchestrator.md`). C3: `roles.json` steps may name `after` steps, `roles ROLE --waves` prints what can start together, and a test refuses an `after` that names a later step. C4: no background commands for agents; the hook's events make a long foreground step visible, so the ban stays. | Changes how the orchestrator works. Decided last. | Larger. |

Step 1 should run on the next real build, or on a repeat of a small family, to get numbers before steps 3 to 6 are started.

## Risks

- **Scoped verification can miss a regression.** The full run stays before every merge and release, and the scoped run is for rounds between them.
- **Parallel workers can change output.** The report is sorted and a test compares one worker with four, so a difference fails the build.
- **The event log can turn into a second journal.** It holds facts about running only (time, task, step, result). Decisions stay in the state file and the journal.
- **Every change touches shared tooling.** The four released flavours use their own copies (Compose decision 001), so a change here applies to new builds only, and a flavour takes it when it is next built.

## Decisions for Jon

1. **Order.** Start with step 1 (observability and timing), then decide the rest from the numbers. Recommended. The alternative is to go straight to step 3, which is the largest measured saving but rests on the two rounds named in item 6 alone.
2. **Where it lives.** A separate branch, `build/tooling-retro`, one commit per step, with the agents' definitions and the runbook changed in their own commits.
3. **Scope.** Tools and runbook for new builds only. The released flavours are not rebuilt.
