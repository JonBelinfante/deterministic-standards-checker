# 1. Researcher

Part of [the agent design](README.md). Status: built, as [.claude/agents/researcher.md](../../.claude/agents/researcher.md), with the hook policy `researcher`. Its fence is tested; it has not done real work yet.

## Purpose

Find out whether the language can be checked to the project's constraints, and gather and pin the sources a standard for it can rest on.

## When it runs

First, once Jon asks for a flavour. Again if the drafter needs a source it does not have.

## Responsibilities

- Establish whether the language can be parsed with the standard library or a parser the checker would write itself, without running anything (PRD F2, F9).
- Identify where the syntax changes between language versions, and which version a baseline should be (the risk Python met in its decision 005).
- Gather the sources of candidate rules: style guides, language proposals, established linters and their rule codes.
- Save each source and record it with `source_register`: address, retrieval date, checksum.
- Propose the real files the rules will be tested on: 5 to 10 public repositories with permissive licences, each with its URL, commit and licence, split by repository into a proxy set and a held-back set, in `<flavour>/docs/design/real-files.json`. Jon approves the list ([real files for testing rules](README.md#real-files-for-testing-rules)). Say so if no suitable files exist.
- Write the "initial thoughts" document, in the form of `python/docs/design/python-standard-initial-thoughts.md`: why the language fits, where rules come from, candidate families, risks, and the decisions for Jon, each with a recommendation.
- Write the comparison of candidate rules with the linters, in the form of `python-standard-comparison.md`, once the drafter has a draft.

## Not its responsibility

Drafting rule texts (agent 2); deciding the baseline or any other choice (Jon).

## Inputs

Jon's request; the constitution; the PRD sections 6, 8, 10 and 14; the Python standard documents as a model.

## Outputs

`<flavour>/docs/design/<flavour>-standard-initial-thoughts.md`, the comparison document, the source register, the saved sources and the proposed `real-files.json`.

## Depends on, and feeds

Depends on Jon's request. Feeds the standard drafter.

## Interactions

With the orchestrator only. The drafter reads its documents.

## Tools

| When | Run | If it fails |
| --- | --- | --- |
| Each time a source is saved | `source_register add REGISTER --id ID --url URL --retrieved YYYY-MM-DD --file SAVED.txt` | Fix the entry; a source that is not registered cannot be cited |
| Before reporting | `source_register check REGISTER` | Restore or re-register the changed copy |

## Guardrails

**Enforced:** tools limited to reading, web search and fetching, and writing in the flavour's `docs/design/` folder. No `Bash` beyond running `source_register`.

**Instructed:** cite every claim to a registered source; never copy a linter's rule text into the standard (licences differ); state uncertainty plainly; send nothing about the user or the project to a web service.

## Done when

`source_register check` passes, and both documents exist with every decision for Jon stated with a recommendation.

## Stop and raise

A language that cannot be parsed without running it; a baseline that would need a PRD amendment; a source whose licence is unclear.

## Report

`task`, `files_changed`, `sources` (count, and any not saved), `decisions_for_jon`, `risks`, `raised`.

## Proposed definition

```yaml
name: researcher
description: Use this at the start of a new checker flavour to research whether the language can be checked without running it, and to gather and pin the sources a standard would rest on. Not for writing rules or code.
tools: Read, Glob, Grep, Write, WebSearch, WebFetch, Bash
model: opus
effort: high
maxTurns: 80
```
