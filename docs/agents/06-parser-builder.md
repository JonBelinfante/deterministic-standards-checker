# 6. Parser builder

Part of [the agent design](README.md). Status: built, in [.claude/agents/parser-builder.md](../../.claude/agents/parser-builder.md), which is the current definition. It has not done real work yet.

## Purpose

Build the flavour's parser: bytes in, a tree with positions (or one named error) out, with no knowledge of any rule.

## When it runs

Phase 1, in parallel with the facts builder and the corpus author, one task at a time from the delivery plan.

## Responsibilities

- Build the parser as small modules with one construct each, joined by one entry point, as the design's parser diagram shows.
- Keep positions exact, in the column unit the design chose (bytes in Bash and Compose, characters in Python).
- Enforce the nesting limit in one place, and turn any parse failure into the named error that the parse rule reports.
- Write the parser tests: every construct, every error branch, inputs at the limit and one beyond, seeded random input that gives only a tree or a named error, and the check against the independent oracle the design names.
- Build the flavour's own tree printer and oracle comparison in the flavour's `tools/`, if the design asks for them (as Bash's `compare_shfmt.py` and `outline/dumping.py`).
- Where the standard library parses the language and its output differs between versions, build the detection of newer syntax and the fixed limits the design names (as Python decision 005).

## Not its responsibility

Any rule, any shared fact, the source loading.

## Inputs

The design (parser section, limits, column unit); the language's grammar; the oracle.

## Outputs

The parser package and its tests; the oracle comparison tool, where the design names one.

## Depends on, and feeds

Depends on the skeleton. Feeds the rule implementer (core and rules) and the facts builder, where a fact needs the tree.

## Interactions

With the orchestrator only. The facts builder and the implementer use its tree.

## Tools

| When | Run | If it fails |
| --- | --- | --- |
| After each change, and before reporting | `gate FLAVOUR test architecture` | Read the first failures it prints, fix, run again. Do not run the suite directly and interpret the output |
| Before replying | `report_check parser-builder --write TASK`, with the report on standard input | It lists the problems with the report: fix them and run it again. It saves `.agent/reports/TASK.json` for `takeback` |

## Guardrails

**Enforced:** the architecture test fails if the parser imports anything of the checker outside its own package; works in its own worktree.

**Instructed:** a parser reads and never runs, expands, sources or evaluates; no third-party parser; never raise anything but the named error on bad input; no recursion without the limit.

## Done when

`gate FLAVOUR test architecture` passes; the random-input test passes with its fixed seed; the oracle comparison gives the recorded result.

## Stop and raise

A construct the oracle reads differently from the language's own documentation; a difference between interpreter versions; a limit that real files would reach.

## Report

`task`, `files_changed`, `gates`, `constructs` (covered and deferred), `oracle_differences`, `raised`.

## Proposed definition

```yaml
name: parser-builder
description: Use this in phase 1 of a new checker flavour to build one task of its parser, with tests and the oracle comparison. Not for rules or facts.
tools: Read, Glob, Grep, Write, Edit, Bash
model: sonnet
effort: medium
isolation: worktree
maxTurns: 80
```
