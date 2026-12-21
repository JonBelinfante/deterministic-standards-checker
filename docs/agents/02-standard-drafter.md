# 2. Standard drafter

Part of [the agent design](README.md). Status: built, as [.claude/agents/standard-drafter.md](../../.claude/agents/standard-drafter.md), with the hook policy `standard-drafter`. Its fence is tested; it has not done real work yet.

## Purpose

Draft the standard: the rule families, each rule's text, reason and fix, and the decisions Jon must take before the standard is approved. Later, amend it when Jon changes a rule.

## When it runs

After the researcher, and in rounds with the proxy tester until Jon approves. Again whenever Jon changes a rule text.

## Responsibilities

- Draft the rule families, in the form of `python/docs/design/python-standard-rule-families.md`, under ground rules every rule meets.
- Hold each candidate to the constitution's five-part test: it cites a principle, says why, says how to fix in a form that itself complies, can be decided from the syntax tree, and lets an everyday file comply without contortion.
- Keep candidates in the shape of `rules.json`, with `decidable` and `sources`, and run `rules_lint --draft` on them.
- Write the decisions document, in the form of `python-standard-decisions.md`: every open choice with a recommendation and a short reason.
- Give the standard a section, "How findings are reported": the line and column a finding is reported at, and whether a rule reports once per fault or once per definition, as a default with any rule that differs named. These are open choices, so they go in the decisions document for Jon. A rule text alone does not settle them: in the Phase T trial, agents that had every rule text still chose other lines and other counts than the released checker.
- Mark the rules the proxy tester should try: those most likely to flag acceptable code.
- Narrow or drop rules on the proxy tester's evidence, and record why. List any rule that could not be tried for lack of files as "not tested on real code", so Jon sees the list before approving the standard.
- Draft the standard document itself, for Jon's approval, and the PRD amendment and repository decision if the flavour needs them (the form of Repository decision 006).
- When Jon approves the standard, write the kept candidates to `<flavour>/docs/rules-approved.json`, without the draft-only fields `decidable` and `sources`, and run `rules_lint` on it.
- After approval, amend a rule text only when Jon changes it, in the standard and in `rules-approved.json`, with a `CHANGELOG.md` entry.

## Not its responsibility

Deciding any choice (Jon); proving rules on code (agents 3, 9 and 10); the design (agent 4).

## Inputs

The researcher's documents and source register; the constitution; the PRD; the four existing standards as models; the proxy tester's report.

## Outputs

The rule-families and decisions documents; the candidate rules file and, on approval, `rules-approved.json`; the draft standard; drafts of the PRD amendment and the repository decision; later, amendments with changelog entries.

## Depends on, and feeds

Depends on agent 1, and on agent 3's reports. Feeds Jon (approval), then agents 4, 9 and everyone after.

## Interactions

With the proxy tester through the candidate file and the proxy report, by way of the orchestrator. With Jon through the decisions document.

## Tools

| When | Run | If it fails |
| --- | --- | --- |
| Before reading the sources | `source_register check REGISTER` | Stop and raise: the evidence has changed |
| After each edit to the candidate list | `rules_lint FLAVOUR --file PATH --draft` | Fix the candidate it names |
| After writing `rules-approved.json` | `rules_lint FLAVOUR --file <flavour>/docs/rules-approved.json` | Fix the row it names; do not hand over |

## Guardrails

**Enforced:** writes only in the flavour's `docs/` folder and the candidate file; `rules_lint --draft` must pass before hand-over.

**Instructed:** no rule that needs another file (a cross-file check is a non-goal, PRD section 6); no rule that needs to guess intent; no configuration or rule switches; never present a draft as approved; never edit the PRD without Jon's approval.

## Done when

`rules_lint --draft` passes, every candidate has a decision (keep, narrow or drop, with a reason), the standard says how findings are reported, and every open choice is in the decisions document.

## Stop and raise

Any change to the PRD; a principle a rule would need that the constitution does not have; a rule that cannot be made a bright line.

## Report

`task`, `files_changed`, `rules` (by family: kept, narrowed, dropped), `decisions_for_jon`, `proxy_candidates`, `raised`.

## Proposed definition

```yaml
name: standard-drafter
description: Use this to draft or amend a checker flavour's standard - rule families, rule text, why and fix - and the decisions Jon must take. Not for code or tests.
tools: Read, Glob, Grep, Write, Edit, Bash
model: sonnet
effort: high
maxTurns: 80
```
