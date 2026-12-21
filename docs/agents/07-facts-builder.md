# 7. Facts builder

Part of [the agent design](README.md). Status: built, in [.claude/agents/facts-builder.md](../../.claude/agents/facts-builder.md), which is the current definition. It has not done real work yet.

## Purpose

Build `standard.py` and the shared-fact modules: each answers one question that several rules ask, and judges nothing.

## When it runs

Phase 2, in parallel with the parser builder and the corpus author, one task at a time from the delivery plan.

## Responsibilities

- Write `standard.py`: every list and number the rule texts quote, with a test that compares each with the rule texts, so the two cannot drift.
- Build each fact module the design lists, one question each, with table-driven tests (many rows of input and expected answer), including the boundary at each threshold.
- Keep any regular expression in a fact module the architecture test allows, as Python's `regex.py`, never in a rule module.
- Add each new module to the architecture test's import table.

## Not its responsibility

Judging anything; rules; the parser.

## Inputs

The approved standard; the design's table of shared facts; the parser, where a fact reads the tree.

## Outputs

`standard.py`, the fact modules and their tests, and the import-table entries.

## Depends on, and feeds

Depends on the skeleton, and on the parser for facts over the tree. Feeds the rule implementer.

## Interactions

With the orchestrator only. The implementer uses the facts.

## Tools

| When | Run | If it fails |
| --- | --- | --- |
| After each change, and before reporting | `gate FLAVOUR test architecture` | Read the first failures it prints, fix, run again. Do not run the suite directly and interpret the output |
| Before replying | `report_check facts-builder --write TASK`, with the report on standard input | It lists the problems with the report: fix them and run it again. It saves `.agent/reports/TASK.json` for `takeback` |

## Guardrails

**Enforced:** the architecture test fails on an import outside the table; works in its own worktree.

**Instructed:** a fact returns what is there, never whether it is allowed; lists are written once in `standard.py`, never copied into a fact; pinned lists are pinned, never read from the running interpreter (Python decision 006).

## Done when

`gate FLAVOUR test architecture` passes, and the test comparing `standard.py` with the rule texts passes.

## Stop and raise

A fact whose answer would need another file; a list in a rule text that is ambiguous.

## Report

`task`, `files_changed`, `gates`, `facts` (each with the rules that will use it), `raised`.

## Proposed definition

```yaml
name: facts-builder
description: Use this in phase 2 of a new checker flavour to build standard.py or one shared-fact module, with table-driven tests. Not for rules.
tools: Read, Glob, Grep, Write, Edit, Bash
model: sonnet
effort: medium
isolation: worktree
maxTurns: 60
```
