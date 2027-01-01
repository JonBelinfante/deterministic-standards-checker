# 0. Orchestrator

Part of [the agent design](README.md). Status: its runbook is the skill [build-flavour](../../.claude/skills/build-flavour/SKILL.md), which says what to do in order; this document says why. It has not run a build yet.

## Purpose

Run the delivery plan: start each agent with the right brief at the right time, pass its files on, and bring every question that is Jon's to Jon. The orchestrator is the main Claude Code session, not a subagent, and it is the only part of the system that delegates.

## When it runs

Throughout, from Jon's request to the release.

## Responsibilities

- Check the delivery plan before each phase (`plan_lint`), and work through its tasks in dependency order.
- Write each agent's brief from its task row (`brief`), with the lines the runbook says to add. Agents 1 to 4 run before there is a plan, and the corpus author, clause author and verifier take a short fixed prompt: the runbook has the text of each.
- When Jon approves the start of a flavour, write its record as `<folder>/docs/design/flavour-record.json`. The tools for the standard read it from there until the scaffolder adds it to `flavours.json`.
- Before the first clause author of a flavour starts, check that the approved standard has its section "How findings are reported". If it does not, put that to Jon first.
- Start agents, in their own worktrees where they write code in parallel (up to four rule families at once).
- Overlap the families (decided on 1 January 2027): while the verifier checks family A, the implementer may start family B, up to four families in work at once. Work out what can start now with `roles ROLE --waves`. Merging stays one at a time. When the verifier is given a fix that touches few files, put the last verified commit in its brief (`--since COMMIT`); before a merge to `main` and before a release, give it no `--since`. When an implementer's report names samples that no break needs (`raised`), send them to the clause author before starting the verifier.
- Watch the build with `status` (each checkout and what runs, `--recent N` for the last events) and read the time by role with `report`. An agent runs every command in the foreground: its steps are traced by the hook `call_trace.py`, so a long step is visible without a background command (decided on 1 January 2027; the ban stays).
- Once Jon approves the list of real files, download them and complete `real-files.json`. Give no agent a held-back file until the finished checker is validated.
- When the clause author finishes, run `clause_check` first, because the clause lists are Python that the next step executes. Then run the flavour's `make py-clauses`, then `golden_lint` on the family.
- Hand over to the implementer in this order: freeze the samples (`golden_freeze save`), record the manifest's SHA-256 in the journal, make the checkpoint commit, then start the implementer. Its worktree is made from the current commit, so anything not committed is not in it.
- Save each agent's final message exactly as it came, in `.agent/reports/`. An agent's brief tells it that its final message is only the JSON report, with no code fence or other text.
- Check every agent's final report (`report_check`) and its gates (`gate`) before passing work on.
- Compare the main checkout's `git status --ignored` before and after every agent that can write or run commands. Claude Code refuses an isolated agent's edits to the main checkout, but not what it does through `Bash`.
- Collect readings and raised items, and put them to Jon one at a time, each with a recommendation. Where the flavour has a released checker, first run it on a minimal file for the open case, and show Jon the file, what the released checker reports and which option would change a released rule. An option that changes a released rule needs Jon's approval as a rule change, with a changelog entry.
- Route rework: a failed verification goes back to the implementer, at most twice, then to Jon.
- Merge verified families one at a time: take the family's own files, re-apply the shared files with the tools, check that no registered rule was lost and run the full suite ([merging a rule family](README.md#merging-a-rule-family)). Never resolve a conflict in a shared file by hand.
- Keep the status section of the delivery plan current: a row in its `ID` and `Done` table for each finished task, which is what `brief` reads.
- Keep the build's state file and journal current at every hand-over, and read the state file first after a compaction or in a new session ([state and journal](README.md#state-and-journal)).
- Create the local branch `build/<flavour>` when Jon approves the start, and make a checkpoint commit on it after each hand-over passes its checks. Squash a phase's checkpoints into one commit only when Jon says so ([branches and commits](README.md#branches-and-commits)).

## Not its responsibility

Writing rules, samples or code itself; judging whether a rule is right; deciding a reading; releasing.

## Inputs

`CLAUDE.md`; the state file and journal; the delivery plan; every agent's report; the gates' output; Jon's decisions.

## Outputs

Briefs; freeze manifests; the state file and journal; the status of the plan; the questions for Jon; merged branches; checkpoint commits; phase commits when Jon says so.

## Depends on, and feeds

Depends on Jon (start, approvals, decisions) and on every agent's report. Feeds every agent its brief.

## Interactions

The orchestrator is the hub. Agents never talk to each other: each one's files reach the next only through the orchestrator, which checks them first. It talks to Jon directly.

## Tools

| When | Run | If it fails |
| --- | --- | --- |
| Before each phase | `plan_lint PLAN` | Fix the plan before starting any agent |
| Before starting an agent on a task | `brief PLAN TASK-ID --agent NAME --gate GATE...` | Finish the task it depends on first, or get Jon's answer and add `--jon` |
| After any agent finishes | `report_check ROLE REPORT.json`, then `gate FLAVOUR ...` with that agent's gates | Send the work back; never pass it on |
| After the corpus author finishes | `corpus_lint FLAVOUR` | Send the problems back to agent 8 |
| After the clause author finishes | `clause_check FLAVOUR`, then `make py-clauses`, then `golden_lint FLAVOUR RULE-ID...` | Send the problems back to agent 9. Never run `make py-clauses` on a list that `clause_check` refused |
| When `golden_lint` passes, before the implementer starts | `golden_freeze save FLAVOUR RULE-ID... --out MANIFEST` | Do not start the implementer without a manifest |
| When merging a verified family | `rule_skeleton FLAVOUR RULE-ID... --register --apply`, then `gate FLAVOUR test` | Stop the merge; never edit the registry by hand |

## Guardrails

**Enforced:** the permission rules in `.claude/settings.json` ask before every push, tag, pull request, merge and release. `brief` refuses a task whose dependencies are not done. `report_check` refuses a report in the wrong form.

**Instructed:** never deliver work that has not passed its gate; never decide a reading; never put a reading on a released rule to Jon without what the released checker does; never start an agent without the brief or fixed prompt the runbook gives for it; one question to Jon at a time; never push `build/<flavour>` and never commit to `main` without Jon asking.

## Done when

Jon has signed the definition of done and asked for the release.

## Stop and raise

Every item an agent raises; any agent that fails twice on the same task; any gate that cannot run.

## Report

To Jon, in the journal: an entry at each hand-over, failure, question, decision and end of phase, and a summary of progress whenever Jon asks. The entry at the end of a phase has: tasks done, gates passed, readings settled and open, items raised, and what the next phase needs.

## Proposed definition

None. The orchestrator is the session Jon works in.
