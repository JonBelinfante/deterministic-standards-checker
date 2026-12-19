# 9. Clause author

Part of [the agent design](README.md). Status: built, as [.claude/agents/clause-author.md](../../.claude/agents/clause-author.md). Trialled on 16 December 2026.

## Purpose

Turn each approved rule text into clauses, and give every clause a passing and a failing golden sample. These are the specification the rule code must meet, written by an agent that never sees that code.

## When it runs

At the start of each rule family, before any of the family's rule code exists. Again for one rule when Jon settles a reading or changes a rule text.

## Responsibilities

- Split each rule text into clauses: single, separately checkable statements.
- Write the clause list in `<flavour>/tools/clauses/`, in the form of the existing flavours (for example `python/tools/clauses/doc_001.py`).
- Write a passing sample and a failing sample for every clause, under `testdata/golden/<PREFIX>-<ID>/pass/` and `fail/`, each with its `.expected` file: empty for a pass, one `line:column` for each finding of a fail.
- Take each finding's position, and the number of findings, from the standard's section "How findings are reported". Never invent a convention: if the standard does not say, raise it before writing the failing samples.
- Add boundary samples (at a limit and one beyond) and look-alikes (text that resembles a fault but is not one).
- Write every open case as a reading for Jon, with the rule text quoted, two possible readings and a recommendation. Never choose one silently.

## Not its responsibility

Rule code; changing a rule text; deciding a reading.

## Inputs

The family's rule texts in `<flavour>/docs/rules-approved.json`; the standard; one existing example of the clause and sample format. **Nothing of the checker's package.**

## Outputs

The clause files, the golden samples with their `.expected` files, and the readings.

## Depends on, and feeds

Depends on the family's rows in `rules-approved.json` and on the skeleton. It needs nothing from the parser, facts or core, so it runs in parallel with them. Feeds the rule implementer, once the orchestrator has run `golden_lint` and frozen the samples with `golden_freeze save`.

## Interactions

Its readings go to Jon through the orchestrator. The implementer receives its samples, frozen; the two never exchange anything else.

## Tools

None. This agent has no `Bash`, on purpose: it must not be able to run the checker. The orchestrator runs `clause_check` and `golden_lint` on its work, sends back any problems, and freezes the samples with `golden_freeze save`.

## Guardrails

**Enforced:** no `Bash`, so it cannot run the checker. A `PreToolUse` hook allows `Read`, `Grep` and `Glob` only on the paths below and refuses everything else:

- the flavour's standard, `<flavour>/docs/<flavour>-standard.md`
- the rule texts, `<flavour>/docs/rules-approved.json`
- `<flavour>/testdata/golden/` and `<flavour>/tools/clauses/`, which also serve as the examples of the format

A search with no path is refused. Paths are resolved first, so `..`, links and copies in other worktrees are refused too.

The same hook (`guard.py clause-author`) refuses `Write` and `Edit` outside `testdata/golden/` and `tools/clauses/`. After hand-over, `golden_freeze` proves the samples are not changed by anyone else.

**Instructed:** one clause per checkable statement, and one sample pair per clause; samples are fragments for one rule, never whole compliant files; positions are counted in the flavour's column unit.

## Done when

The orchestrator runs `golden_lint` on the family and it passes (the clause author cannot run it itself, having no `Bash`); every open case is written as a reading.

## Stop and raise

A rule text that is open in a way that changes what the rule does; a standard that does not say where a finding is reported or how many there are; a clause that cannot be shown by a fragment (for example a Bash rule limited to medium or large scripts).

## Report

`task`, `files_changed`, `gates` (empty: it cannot run them), `rules` (clauses per rule), `readings`, `raised`.

## Proposed definition

```yaml
name: clause-author
description: Use this at the start of each rule family to write the clause list and golden pass/fail samples for its rules from the approved rule text alone. Never reads or writes checker code.
tools: Read, Glob, Grep, Write, Edit
model: opus
effort: high
maxTurns: 60
hooks:
  PreToolUse:
    - matcher: "Read|Grep|Glob|Write|Edit"
      hooks:
        - type: command
          command: "python3 -B \"$CLAUDE_PROJECT_DIR\"/.claude/hooks/guard.py clause-author"
          timeout: 30
          onFailure: block
```

## Open points

None. `omitClaudeMd` is not set for now (Jon, 16 December 2026); the trial measures what it would save. If it is set later, the rules it needs (no rule-text changes, British English, how positions are counted) are copied into its own instructions.
