# 11. Verifier

Part of [the agent design](README.md). Status: built, as [.claude/agents/verifier.md](../../.claude/agents/verifier.md). Not yet trialled.

## Purpose

Check a family the implementer says is done, independently, and report pass or fail with the evidence. The verifier never fixes anything.

## When it runs

After each implementer task: each core task and each rule family. Again after each round of rework.

## Responsibilities

- Confirm that no sample or clause changed since the hand-over (`golden_freeze check`).
- Run the gates: `gate FLAVOUR test golden architecture complexity docs branch`.
- Run `golden_lint` and `rules_lint` on the family.
- Run every tool from the main checkout, pointing it at the implementer's worktree with `--root`: the worktree's own copy of the tools could have been edited.
- Run `mutate` on every rule of the family. For each branch not reached and each break that survived, say whether a sample is missing (and what it would contain) or the break changes nothing the rule reports. A missing sample goes back to the clause author; in the Phase T trial the whole list goes to Jon.
- Read each rule class against the design: one hook, no override of `check`, no import of another rule, reason and fix not in the code, no value printed in a finding, facts used rather than recomputed.
- Run the corpus test for the rules built so far, where the corpus exists. A rule that fires on a good file is wrong until shown otherwise.
- Write a verdict for the family: pass, or fail with each problem and where it is.

## Not its responsibility

Fixing anything; deciding a reading; approving a rule text.

## Inputs

The implementer's files and report; the freeze manifest; the design; the corpus.

## Outputs

The verification report only.

## Depends on, and feeds

Depends on the implementer, and on the freeze manifest the orchestrator saved. Feeds the orchestrator: a pass moves the family on, and a fail goes back to the implementer, at most twice, then to Jon.

## Interactions

None with the implementer directly: its report goes to the orchestrator, which re-briefs the implementer.

## Tools

| When | Run | If it fails |
| --- | --- | --- |
| First, before anything else | `shasum -a 256 MANIFEST`, compared with the value in the journal, then `golden_freeze check MANIFEST --root WORKTREE` | Stop. Fail the family and name the changed files |
| Then | `golden_one FLAVOUR RULE-ID --root WORKTREE` for every rule. It runs the checker on the samples and no test code | Fail the family with the differences it prints |
| Then | `gate FLAVOUR test golden architecture complexity docs branch --root WORKTREE --tests-once --jobs 6` (add `--since COMMIT` in a round after a fix) | Fail the family with the failures it prints |
| Then | `golden_lint FLAVOUR RULE-ID... --root WORKTREE` and `rules_lint FLAVOUR --root WORKTREE` | Fail the family with the problems it prints |
| Last, only when all of the above pass | `mutate FLAVOUR RULE-ID... --root WORKTREE --jobs 4`, every rule of the family in one call, in the foreground | Not a failure in itself. Sort each finding into a missing sample or a harmless break |

All are run from the main checkout, each with `--root WORKTREE`. `rules_lint` still reads the approved rule texts from the main checkout.

## Guardrails

**Enforced:** `disallowedTools: Edit, Write`, so it cannot change a file through the editing tools. A `PreToolUse` hook (`guard.py verifier`) refuses reads outside the repository and `Bash` commands that name outside paths, the network or a built checker. The orchestrator compares `git status` before and after the verifier runs, so a change made through the shell is caught.

**Instructed:** report, never repair; a gate that could not run is a failure, never a pass; quote file and line for every problem.

## Done when

A verdict is written for every rule of the family, backed by tool output.

## Stop and raise

A sample changed after the freeze; a break that survives and that a sample cannot catch; a design rule broken in a way the architecture test does not see.

## Report

`task`, `files_changed` (empty: it changes nothing), `readings`, `verdict` (pass or fail), `gates`, `freeze` (unchanged or the files changed), `mutations` (one entry for each branch not reached and each break that survived: `rule`, `line`, `before`, `after`, `verdict` of `missing-sample` or `harmless`, and `reason`; for a branch, `before` is the branch and `after` is empty), `problems` (file, line, rule, what), `raised`.

## Proposed definition

```yaml
name: verifier
description: Use this after the rule implementer finishes a family or a core task, to check it independently with the gates, the freeze check and mutation. Reports only, never fixes.
tools: Read, Glob, Grep, Bash
disallowedTools: Edit, Write
model: sonnet
effort: high
maxTurns: 60
hooks:
  PreToolUse:
    - matcher: "Read|Grep|Glob|Write|Edit|Bash"
      hooks:
        - type: command
          command: "python3 -B \"$CLAUDE_PROJECT_DIR\"/.claude/hooks/guard.py verifier"
          timeout: 30
          onFailure: block
```

## Open points

None. `omitClaudeMd` is not set for now (Jon, 16 December 2026); the trial measures what it would save. If it is set later, the rules the verifier checks are copied into its own instructions.
