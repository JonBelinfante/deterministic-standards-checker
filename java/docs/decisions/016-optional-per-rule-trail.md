# Java decision 016. The optional per-rule trail

Status: **Approved by Jon Belinfante on 30 December 2026 (the build was approved; the details below are for him to read).**

## What Bash decision 017 settled

Bash decision 017 added an optional trail of every rule execution (PRD F11, AC22, constitution P8). It is a view of the same verdict, so it cannot disagree with it. It holds no time, host, user, environment value or absolute path, so the same inputs give the same trail byte for byte. It carries lineage: the SHA-256 of each input file, the hash of the rule catalogue, and the versions and thresholds in force. A rule that did not apply says why. It is written only after a complete run. A trail that cannot be written is exit 2. Without the option nothing changes.

Java builds the same behaviour and the same format. This decision records what is the same, and what Java settled where it differs.

## The same as Bash

- `check --trail FILE`. It is checked first: the file may not be one of the inputs, and its folder must exist (exit 2, before any work). An old trail is removed before the work starts.
- The trail is written after a complete run and before the verdict is printed. A run that ends with exit 3 writes none. A trail that cannot be written is exit 2 and prints no verdict. A write that fails part-way removes the file, so the trail is whole or absent.
- It is the one file the checker writes. Without `--trail` nothing is opened for writing, and the verdict and the exit codes are byte-identical to what they were.
- The format is JSON Lines, in a fixed order: a `run` record, then for each file (in byte order of its path) a `file` record and a `rule` record for each of the 135 rules in ID order, then a `result` record. A `rule` record says `clean`, `findings` (how many, and the line and column of each) or `not-applicable` with a reason.
- The reasons are `outside-tier`, `no-tree` and `nothing-to-check`.

## What Java settled

1. **The reason is decided by the orchestrator, in the order of `Rule.check`.** A rule that is not for the kind of the file (a file with no kind counts as outside every rule that is not for all three kinds) is `outside-tier`. Otherwise, a rule that was not applicable on a file that is not in the state `parsed` (the states of decision 005: `newer`, `not-parsed` and `not-utf8`) is `no-tree`. Otherwise it is `nothing-to-check`. No rule class and no rule result changed; the orchestrator reads `applies_to` and the state of the file after the rule has answered.
2. **Decision 005 is followed by the verdict.** Whatever the verdict's `rulesApplied` and `rulesNotApplicable` say, the trail says. LAY-001 is applied in every state, LAY-002 is applied on a parsed file and a file that is not UTF-8, STRUCT-001 on a file that does not parse, and STRUCT-002 on a file in a newer form. Each of the others is `no-tree` on those files. "No tree" is also the reason on a file in a newer form: the rule did not judge a tree.
3. **Names.** The `file` record says `kind` (the verdict's name for it, decision 002) and `state` (the state of decision 005), where Bash says `tier` and `parsed`. The `run` record says `thresholds` where Bash says `config`.
4. **No `parser` entry.** The parser is part of the checker (decision 001), so it has no version of its own. The checker version in the `run` record is its version.
5. **How the pieces reach the trail.** The verdict now also carries the state of each file and the reason of each rule that was not applicable. Neither is printed in the text or the JSON verdict. The module `trail.py` imports only `verdict`; the command line gives it the hash of the catalogue, the stage of each rule and the bytes of each input (`trail.Lineage`). `trail.py` and `catalogue.py` are the only modules that use `hashlib`.
6. **What the file names are compared with.** The trail is not one of the inputs if it does not name the same file as an input, in the written form or after the `..` parts are folded away, and not if it is a link to an input. An input name is relative to the root, a trail name is relative to the working folder.
7. **Where the writing is.** `sources.py` writes, removes and checks the trail, so it stays the module that opens files. The architecture test lets `trail.py` open nothing.
8. **The checker version is still 0.1.0.** The change is listed under Unreleased in the changelog.

## Why

The same format means one reader can read the trail of both checkers. Putting the reason in the orchestrator keeps the rules free of it, which is what the build had to do: no rule class changes. Following the verdict, and not the standard's table, means the trail cannot disagree with the verdict.

## What follows

- `javacheck/trail.py`, with changes to `cli.py`, `orchestrator.py`, `sources.py` and `verdict.py`.
- Tests: `tests/test_cli_trail.py`, `tests/test_cli_trail_lineage.py` and `tests/test_cli_trail_files.py`, and a case in `tests/test_build.py`. The architecture tables and the safety rule (only the named trail file is opened for writing) are updated.
- The solution design, the test strategy and the definition of done still say that the trail is not built. They are for Jon to amend.
- Cost: 135 lines for each file checked. That is why the trail is optional.

## Options for Jon

- Give `no-tree` only to the rules that need a tree, and `nothing-to-check` to a rule that judges the state of a newer file. This needs a property on each rule class. Not recommended.
- Write `tier` and `parsed` as Bash does. It makes the two formats identical key by key. Not recommended: Java calls the first `kind` in its verdict.
