# 8. Corpus author

Part of [the agent design](README.md). Status: built, in [.claude/agents/corpus-author.md](../../.claude/agents/corpus-author.md), which is the current definition. Its hook was tested in a live agent on 17 December 2026. It has not done real work yet.

## Purpose

Write whole sample files from the standard alone (good files, near-misses, files that break one rule, poor and legacy files), so the finished checker can be judged against evidence it did not shape.

## When it runs

Phase K, in parallel with phases 1 to 3, **only after Jon has agreed the corpus plan**. `CLAUDE.md` says no sets of whole files are written without his agreement.

## Responsibilities

- Write the comfort files: the standard's own examples, word for word.
- Write each set the corpus plan names, in the sizes it names: good, near-miss, failures (one for each rule), poor and legacy.
- Give each file its kind declaration, where the flavour has one, and a header comment saying what it is for.
- Record each file in the intent file: its set and the rule it guards or breaks.
- For a near-miss, name the rule it stops from firing too often.

## Not its responsibility

Recording the checker's verdicts on the corpus (that is `make_corpus.py`, once the checker exists); deciding the corpus size (Jon).

## Inputs

The approved standard and the corpus plan, **and nothing of the checker**.

## Outputs

The comfort files, the corpus files and the intent file.

## Depends on, and feeds

Depends on the approved standard and Jon's agreement. Feeds the verifier and the hardener (the corpus test) and the release engineer (the comfort files in the CI clean job).

## Interactions

With the orchestrator only. It never sees the implementer's work, and the implementer never edits the corpus.

## Tools

None. This agent has no `Bash`. The orchestrator runs `corpus_lint` on its work and sends back any problems.

## Guardrails

**Enforced:** no `Bash`, so it cannot run the checker. A `PreToolUse` hook allows `Read`, `Grep` and `Glob` only on the paths below and refuses everything else, so its files come from the standard and not from the code:

- the flavour's standard, `<flavour>/docs/<flavour>-standard.md`
- the corpus plan
- `<flavour>/corpus/`, including the intent file
- `<flavour>/testdata/comfort/`

A search with no path is refused. Paths are resolved first, so `..`, links and copies in other worktrees are refused too.

A second hook refuses `Write` outside the corpus, the comfort folder and the intent file.

**Instructed:** write files an everyday author would write, not files built to trip a rule; never copy a file from a real project without its source and licence recorded; no generated files beyond the plan's sizes.

## Done when

The orchestrator runs `corpus_lint` on the result and it passes. The corpus author cannot run it itself, because it has no `Bash`.

## Stop and raise

A rule for which no everyday file can show a failure; a rule text the author cannot write a near-miss for.

## Report

`task`, `files_changed`, `sets` (count each), `rules_without_failing_file`, `raised`.

## Proposed definition

```yaml
name: corpus-author
description: Use this in phase K of a new checker flavour, after Jon agrees the corpus plan, to write whole sample files from the standard alone. Never reads checker code.
tools: Read, Glob, Grep, Write
model: opus
effort: high
maxTurns: 80
hooks:
  PreToolUse:
    - matcher: "Read|Grep|Glob"
      hooks:
        - type: command
          command: "python3 -B \"$CLAUDE_PROJECT_DIR\"/.claude/hooks/guard.py corpus-author"
          timeout: 30
          onFailure: block
    - matcher: "Write"
      hooks:
        - type: command
          command: "python3 -B \"$CLAUDE_PROJECT_DIR\"/.claude/hooks/guard.py corpus-author"
          timeout: 30
          onFailure: block
```

Each reads the tool call on standard input, and exits with code 2 and a reason when the path is outside what is allowed.
