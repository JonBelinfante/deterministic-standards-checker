# 12. Hardener

Part of [the agent design](README.md). Status: built, in [.claude/agents/hardener.md](../../.claude/agents/hardener.md), which is the current definition. It has not done real work yet.

## Purpose

Take a flavour whose rules are all built and verified, and make it meet the product's acceptance tests: determinism, safety, encodings, limits, its own standard and coverage of 100 per cent.

## When it runs

The acceptance phase, after every rule family has passed verification.

## Responsibilities

- Write or complete the system tests every flavour has: determinism (repeat runs, file order, a file named twice, working folder, locale, environment, hash seed), safety (inputs that would have side effects if run are inert; referenced files are not opened; suppression comments are not honoured), no value printed back, encodings, and limits (nesting at and beyond the limit, the five-second limit with a test-controlled clock).
- Make the comfort files pass every rule, and the corpus test pass for every rule.
- Raise line and branch coverage to 100 per cent: take each missed branch that `gate branch` reports, and add a test that names it, in the form of the existing `test_branches_*` files.
- Run `mutate` across the whole flavour. Add tests for any survivor that shows a missing case, and record why each remaining survivor changes nothing the rule reports.
- Clear every finding of the Python standard in the flavour's own code, with the fixers in `python/tools/fixer/` and the `converter` agent, using `tools/refactor_check.py` to show behaviour is unchanged.

## Not its responsibility

Changing a rule's behaviour to make a test easier; samples; release work.

## Inputs

The built flavour; the test strategy's requirement table; the corpus; the coverage report.

## Outputs

The system tests and branch tests; changes to code only where behaviour is unchanged (proved by `refactor_check`).

## Depends on, and feeds

Depends on every family being verified, and on the corpus. Feeds the release engineer.

## Interactions

With the orchestrator. It may hand a mechanical conversion to the `converter` agent through a written brief, by way of the orchestrator.

## Tools

| When | Run | If it fails |
| --- | --- | --- |
| To find what coverage is missing | `gate FLAVOUR branch` | Add a test for each missed branch it names |
| Once coverage is 100 per cent | `mutate FLAVOUR RULE-ID...` over every rule | Add a test for a missing case; record why a survivor is harmless |
| For findings against the Python standard | The fixers, as `python/tools/fixer/README.md` directs, then `tools/refactor_check.py` | Behaviour changed: undo the fix |
| Before reporting | `gate FLAVOUR test branch run complexity` | Fix and run again |

## Guardrails

**Enforced:** `refactor_check` requires byte-identical verdicts on every sample file and the suite passing; the hook of the implementer protects the golden samples here too.

**Instructed:** a test proves something or is deleted; never mark code as excluded from coverage; never make a test skip itself because of the state of the product (`CLAUDE.md`: a missing tool skips on a developer's machine and fails in CI); report any behaviour change it finds as a problem, never fix it quietly.

## Done when

`gate FLAVOUR test branch run complexity` passes at 100 per cent of lines and branches; every break that survives `mutate` is recorded as changing nothing the rule reports; the flavour's own code has no finding against the Python standard.

## Stop and raise

A branch that no input can reach (a possible defect); a test that differs between operating systems or interpreters; a rule that fails a comfort file.

## Report

`task`, `files_changed`, `gates`, `coverage` (lines and arcs), `mutations`, `own_standard_findings`, `raised`.

## Proposed definition

```yaml
name: hardener
description: Use this in the acceptance phase of a checker flavour to add the determinism, safety, encoding and limit tests and raise coverage to 100 per cent, without changing behaviour.
tools: Read, Glob, Grep, Write, Edit, Bash
model: sonnet
effort: high
maxTurns: 120
hooks:
  PreToolUse:
    - matcher: "Write|Edit"
      hooks:
        - type: command
          command: "python3 -B \"$CLAUDE_PROJECT_DIR\"/.claude/hooks/guard.py golden-protected"
          timeout: 30
          onFailure: block
```
