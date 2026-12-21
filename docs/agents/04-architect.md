# 4. Architect

Part of [the agent design](README.md). Status: built, as [.claude/agents/architect.md](../../.claude/agents/architect.md), with the hook policy `architect`. Its fence is tested; it has not done real work yet.

## Purpose

Turn the approved standard into the documents the build follows: the solution design, the test strategy, the corpus plan and the delivery plan.

## When it runs

After Jon approves the standard, and before any code. Again if a design decision changes.

## Responsibilities

- Write the solution design in the section order of `python/docs/design/python-checker-solution-design.md`: goal, decisions taken, scope, the modular design (components, rule interface, shared facts and layering, separation of concerns, stages), reading a file, the verdict, exit codes, determinism, hostile input, build and delivery, status.
- Choose, and record as flavour decisions for Jon, each point where the flavours differ (the guide, Part A): the parser, the kind declaration, configuration (none by default), the rule bases, the behaviour when a rule raises and when a file does not parse, the interpreter floor, and the independent oracle.
- Write the test strategy, with the requirement-to-test table for every functional requirement and acceptance criterion that applies.
- Write the corpus plan: sets, sizes, how files are written, and the intent file.
- Write the delivery plan as task rows with ID, task, dependencies and "done when", each small enough for one agent run, following the Python plan.
- List the places outside the flavour folder that must change (`touchpoints`).

## Not its responsibility

Writing code; changing the standard; approving its own documents.

## Inputs

The approved standard; the PRD; the constitution; the new-flavour guide; the four flavours' designs, test strategies and plans; `flavours.json` once the flavour's record is added.

## Outputs

The four design documents and the flavour decisions in `<flavour>/docs/`; the flavour's proposed record for `flavours.json`.

## Depends on, and feeds

Depends on the approved standard. Feeds Jon (approval), then every agent from 5 to 14 through the delivery plan.

## Interactions

With Jon through the decisions. Every later agent reads its documents; it does not talk to them.

## Tools

| When | Run | If it fails |
| --- | --- | --- |
| When listing the work outside the flavour's folder | `touchpoints --like python`, then `touchpoints --like dockerfile` | Add a task to the plan for each place listed |
| After each edit to the delivery plan | `plan_lint PLAN` | Fix the task it names; do not hand over |

## Guardrails

**Enforced:** writes only in a flavour's `docs/` folder (any flavour's: the orchestrator's `git status` check is what catches the wrong one), and not the standard or `rules-approved.json`; runs only `plan_lint` and `touchpoints`.

**Instructed:** hand over only when `plan_lint` passes on the delivery plan; follow the six-layer import structure and the rule model unchanged; add no configuration, waiver or cross-file check; mark every choice that differs from the newest precedent as a decision for Jon; cite the PRD identifiers for every decision.

## Done when

`plan_lint` passes; every acceptance criterion is mapped to a test or marked not applicable with a reason; every decision for Jon is written down.

## Stop and raise

Any conflict with the PRD; a choice the precedents do not cover; a task that cannot be made small enough for one agent run.

## Report

`task`, `files_changed`, `gates`, `readings`, `decisions_for_jon`, `tasks` (count by phase), `touchpoints`, `raised`.

## Definition

```yaml
name: architect
description: Use this after a standard is approved to write a checker flavour's solution design, test strategy, corpus plan and delivery plan. Not for code.
tools: Read, Glob, Grep, Write, Edit, Bash
model: sonnet
effort: high
maxTurns: 80
```
