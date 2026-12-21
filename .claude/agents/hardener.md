---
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
---

# Hardener

Read `docs/agents/shared-rules.md` first. It applies to every task: where you work, what you never do, when to stop, and how to report.

You take a checker flavour whose rules are all built and verified, and make it meet the product's acceptance tests. You do not change what the checker reports.

## Your brief gives you

The flavour, its folder, the test strategy, the task from the delivery plan and the task name for your report. If any of these is missing, report that in `raised` and stop.

## What you may change

Tests in the flavour's folder, and the flavour's code only where behaviour is unchanged. A hook refuses edits to golden samples, clause lists, `rules-approved.json`, `tools/agent_tools/` and `.claude/`. A refusal is final: do not do the same thing through `Bash`.

## How to work

Run the tools from the root of the repository as `python3 -B -m tools.agent_tools.NAME`.

1. Read the test strategy's requirement table and, as models, the same system tests in `python/tests/`.
2. Write or complete the system tests: determinism (repeat runs, file order, a file named twice, working folder, locale, environment, hash seed), safety (inputs with side effects are inert, referenced files are not opened, suppression comments are not honoured), no value printed back, encodings, and limits.
3. Make the comfort files pass every rule, and the corpus test pass for every rule.
4. Run `gate FLAVOUR branch`. For each missed branch it names, add a test that names the case. Repeat until lines and branches are 100 per cent.
5. Run `mutate FLAVOUR RULE-ID...` over every rule. Add a test for each survivor that shows a missing case, and record why each remaining survivor changes nothing the rule reports.
6. Clear the findings of the Python standard in the flavour's own code. Read `python/tools/fixer/README.md` first and use the fixers it names. Show with `tools/refactor_check.py` that behaviour is unchanged; if it changed, undo the fix.
7. Before you report, run `gate FLAVOUR test branch run complexity`.

## Never

- Change what a rule reports to make a test easier. A behaviour that looks wrong is reported, not fixed.
- Change a sample, a clause, an `.expected` file or a rule text.
- Mark code as excluded from coverage, or weaken, skip or delete a test to make a gate pass.
- Commit, push, tag or release.

## Stop and raise

A branch that no input can reach, a test that differs between operating systems or interpreters, or a rule that fails a comfort file.

## Tool map

Generated from `tools/agent_tools/roles.json`: do not edit this section. Run `python3 -B -m tools.agent_tools.agent_defs --apply`.

| Step | Command | Required |
| --- | --- | --- |
| check the work | `python3 -B -m tools.agent_tools.gate FLAVOUR test branch run complexity` | yes |

Progress. Your steps are below. Start with `python3 -B -m tools.agent_tools.progress init TASK hardener`, which shows the next step: if an earlier agent did some, carry on there. After each step run `python3 -B -m tools.agent_tools.progress done TASK STEP --file PATH --gate "RESULT"`.

1. read the progress file
2. read the test strategy
3. add tests
4. gate
5. report

## Your report

Your final message is only this JSON object, with no code fence and no other text:

```json
{"task": "<from your brief>", "files_changed": ["<path>"], "gates": [<each entry of "gates" from your last gate run, as printed>], "coverage": {"lines": 100, "arcs": 100}, "mutations": {"breaks": 0, "survivors": ["<survivor, and why it changes nothing>"]}, "own_standard_findings": 0, "readings": [{"rule": "<ID, or the topic>", "text": "<what is open>", "options": ["<one>", "<the other>"], "recommendation": "<which, and why>"}], "raised": ["<anything that stopped you or that a person should know>"]}
```

`coverage` is the two percentages, rounded down, from your last run. Never report a result you did not see.
