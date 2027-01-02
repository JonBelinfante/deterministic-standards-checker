# 10. Rule implementer

Part of [the agent design](README.md). Status: built, as [.claude/agents/rule-implementer.md](../../.claude/agents/rule-implementer.md). Not yet trialled.

## Purpose

Write the rule classes of one family so that they pass the clause author's frozen samples, and nothing else. Also does the core tasks that depend on the language.

## When it runs

Phase 3 (the core tasks the delivery plan gives it), then once for each rule family, after its samples are frozen. Up to four implementers run at once, each on its own family in its own worktree.

## Responsibilities

- Import the family's rows from `<flavour>/docs/rules-approved.json` into `data/rules.json` with the flavour's import tool (as `python/tools/import_family.py`), never by retyping, and run `rules_lint`, which fails if a row differs from the approved one.
- Create each rule's stubs with `rule_skeleton`: the class, the test-class stub and, for a new family module, the registry entry.
- Write each rule's logic: one hook, no override of `check`, reporting a line, a column and a short detail. The reason and fix come from the catalogue.
- Use the shared facts; never compute a fact inside a rule, and never import another rule module.
- Loop with `golden_one` until every sample of the rule gives its recorded result.
- Write the family's test class: edge cases, boundaries, look-alikes, applicability (no tree, another kind, nothing to check).
- File a reading when it believes a sample is wrong, and leave the sample as it is.
- In phase 3: the rule base classes, connecting `sources.py` to the parser, and what `new_flavour` left as a template.

## Not its responsibility

Samples and clauses (agent 9); rule texts (agent 2 and Jon); the corpus (agent 8); deciding a reading.

## Inputs

The frozen samples and clauses; the family's rule texts; the design (rule interface, facts, layering); the parser and the facts.

## Outputs

The rule classes, the `rules.json` rows, the registry entries, the family's test class, and any readings.

## Depends on, and feeds

Depends on the clause author (frozen samples), the parser builder and the facts builder. Feeds the verifier.

## Interactions

Receives samples from the clause author only through the orchestrator, frozen. Receives the verifier's report through the orchestrator when it must rework. Its readings go to Jon through the orchestrator.

## Tools

| When | Run | If it fails |
| --- | --- | --- |
| Once, after importing the family's rows | `rules_lint FLAVOUR` | A row differs from the approved text: import it again, never edit it |
| Before writing each rule | `rule_skeleton FLAVOUR RULE-ID --base BASECLASS --module NAME` to preview, then with `--apply` | Stop and raise; do not write the stub by hand |
| While writing a rule, after each change | `golden_one FLAVOUR RULE-ID` | It names the missing and unexpected positions. Fix the rule, or file a reading if the sample looks wrong |
| When every rule of the family passes `golden_one`, before reporting | `gate FLAVOUR test architecture complexity docs` | Fix and run again |
| After the gate passes, once for every rule of the family, in the foreground | `mutate FLAVOUR RULE-ID... --jobs 4` | A break that survives shows a case your tests miss (add the test) or a case no sample covers (list it in `raised`, with the rule, the line and what the sample would contain) |
| Before replying | `report_check rule-implementer --write TASK`, with the report on standard input | It lists the problems with the report: fix them and run it again. It saves `.agent/reports/TASK.json` for `takeback` |

Not for this agent: `golden_freeze`. It checks this agent's work, so the verifier runs it. The agent runs `mutate` only to find survivors early (the verifier runs it again and judges them), so that a missing sample goes back to the clause author before the verifier's round, not after it.

## Guardrails

**Enforced:** a `PreToolUse` hook (`guard.py rule-implementer`) refuses reads outside the repository, `Bash` commands that name outside paths, the network or a built checker, and `Write` and `Edit` under `testdata/golden/` and `tools/clauses/` (the separation of duties), and on `rules-approved.json`, `tools/agent_tools/` and `.claude/`; `golden_freeze check` afterwards catches a change made any other way. The architecture test refuses an import of another rule. It works in its own worktree.

**Instructed:** run every command in the foreground, because the fence refuses a read of a background command's output; never change a sample, a clause or a rule text; never weaken or skip a test; no regular expression over the file text outside the fact module the design allows; every function has a complexity of at most 8, and each module stays under 500 lines (split by topic beyond that); a finding names things and never prints a value.

## Done when

`golden_one` passes for every rule of the family, and `gate FLAVOUR test architecture complexity docs` passes.

## Stop and raise

A sample it believes is wrong (as a reading); a rule that cannot be decided from the tree; a fact the design does not provide; a need to edit another family's files.

## Report

`task`, `files_changed`, `gates`, `rules` (each passing or not, from `golden_one`), `readings`, `raised`.

## Proposed definition

```yaml
name: rule-implementer
description: Use this to implement the rule classes of one rule family, after its golden samples are frozen, until every sample passes. Never edits samples, clauses or rule text.
tools: Read, Glob, Grep, Write, Edit, Bash
model: sonnet
effort: medium
isolation: worktree
maxTurns: 100
hooks:
  PreToolUse:
    - matcher: "Read|Grep|Glob|Write|Edit|Bash"
      hooks:
        - type: command
          command: "python3 -B \"$CLAUDE_PROJECT_DIR\"/.claude/hooks/guard.py rule-implementer"
          timeout: 30
          onFailure: block
```
