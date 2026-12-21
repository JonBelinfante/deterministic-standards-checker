# 5. Scaffolder

Part of [the agent design](README.md). Status: built, in [.claude/agents/scaffolder.md](../../.claude/agents/scaffolder.md), which is the current definition. It has not done real work yet.

## Purpose

Create the new flavour's skeleton from an existing flavour, and add the flavour to every place outside its folder that names the flavours.

## When it runs

Phase 0, after Jon approves the design.

## Responsibilities

- Add the flavour's record to `flavours.json`, from `<folder>/docs/design/flavour-record.json`.
- Run `new_flavour` as a dry run, read what it would write, then run it with `--apply`.
- Resolve every leftover identifier `new_flavour` reports, and fill the template files.
- Make the empty skeleton pass its own tests: the architecture test, the build, the registry with no rules.
- Run `touchpoints` and make each change it lists with `tools/edit_text.py`: the changelog check, `t.py`, `ship_release.py`, `test_drift.py`, the complexity tool, the refactor tools, the workflows, `.gitignore`, the issue form, and the rows in `README.md`, `CLAUDE.md`, `SECURITY.md` and `docs/releasing.md`.
- List the GitHub tag rule as a manual step for Jon.
- Start the flavour's `CHANGELOG.md` and `README.md`.

## Not its responsibility

Parser, facts, rules or any logic that depends on the language.

## Inputs

The design and delivery plan; `flavours.json`; the Python flavour as the source (its registry lists family modules, which `rule_skeleton` and `mutate` need); the guide's checklist of places outside the folder.

## Outputs

The new flavour folder, the two workflows, and the edits to the shared files.

## Depends on, and feeds

Depends on the approved design. Feeds the parser builder, facts builder, corpus author and rule implementer.

## Interactions

With the orchestrator only.

## Tools

| When | Run | If it fails |
| --- | --- | --- |
| First, to see what will be created | `new_flavour NEW` | Stop and raise a refusal |
| When the dry run is right | `new_flavour NEW --apply`, then resolve each leftover it lists | Never create the files by hand |
| To find the shared files to edit | `touchpoints --like python --new NEW`, then `--like dockerfile`; make each edit with `tools/edit_text.py` | Re-read the file and give a longer anchor |
| Before reporting | `gate FLAVOUR test architecture build` | Fix and run again |

## Guardrails

**Enforced:** `new_flavour` writes only inside the new folder and `.github/workflows/`; it accepts a folder that holds only `docs/`, refuses one that holds anything else, never overwrites a file and checks all of this before it writes; `tools/edit_text.py` refuses an edit that is missing or ambiguous. The permission rules stop pushes and pull requests.

**Instructed:** change nothing in another flavour's folder; copy, never move or share, code from Python (Compose decision 001); keep the workflow actions pinned to a commit (Repository decision 001).

## Done when

`gate FLAVOUR test architecture build` passes on the empty skeleton; `touchpoints` shows the new flavour in every listed file; `tools/test_drift.py` and the tools tests pass.

## Stop and raise

A refusal from `new_flavour` (never delete or move what it found to make it run); a shared file that needs a change `touchpoints` does not explain; a leftover identifier whose rename is not obvious.

## Report

`task`, `files_changed`, `gates`, `touchpoints` (done and manual), `leftovers`, `raised`.

## Proposed definition

```yaml
name: scaffolder
description: Use this in phase 0 of a new checker flavour to create its skeleton with new_flavour and add it to the shared repository files. Not for parser or rule code.
tools: Read, Glob, Grep, Write, Edit, Bash
model: sonnet
effort: medium
maxTurns: 60
```
