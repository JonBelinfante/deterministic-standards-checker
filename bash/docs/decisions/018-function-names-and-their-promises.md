# 018: Function names must say something, and a read-only name must not delete

<!-- toc -->

- [Context](#context)
- [Decision](#decision)
- [What was deliberately not decided or built](#what-was-deliberately-not-decided-or-built)
- [Consequences](#consequences)

<!-- tocstop -->

Date: 12 November 2026. Accepted by Jon Belinfante, who agreed the direction and asked for the rules to be added. This is a standards decision (what "compliant" means) made under decision 010. It moves the Bash standard to **version 3** and the rule count from 160 to 163.

## Context

The standard already rejects some bad function names: a single letter (NAM-004), anything that is not lower snake case (NAM-001), and a name that hides a builtin or a command, such as `read()` or `cat()` (FUN-003). A name such as `x1()`, `hr()` or `_ts()` still passed, and nothing checked that a function named for reading does only reading.

Real natural-language processing was ruled out. It is statistical, needs models and dependencies, and its output can change between versions. It also conflicts with the Product Requirements Document (PRD), which rules out model or probabilistic logic in the verdict. It also conflicts with the standard-library-only, byte-reproducible design. The rules use pinned word lists and a fixed grammar instead. A prototype was run first on the reference corpus, the converted `pg-replication` scripts and their originals: it caught `q`, `hr`, `_ts`, `_log_footer` and `_stamp_and_tee`, and showed that a rule demanding a verb first would wrongly flag good names such as `extension_of`, `used_percent`, `largest_files` and `sql_in_recovery`.

## Decision

Three new rules, all stage 4, profile A (they apply to embedded shell too), every tier.

| Rule | What it requires | Principles |
| --- | --- | --- |
| NAM-006 | Every word of a function name is at least three letters, or on a short list (`at as by db id in ip is no of ok on or to up`). A word that is one letter plus digits (`x1`) or only digits is not a word. A name does not start or end with `_`. A single-letter name is NAM-004's. | P3, P2 |
| NAM-007 | A function name has none of the vague words `stuff thing things foo bar baz qux misc util utils helper helpers func fn stub hack`. | P3, P2 |
| FUN-004 | A function whose name starts with a read verb (`check count find get has is list print read report show validate verify`) does not delete, stop a process, or run code it cannot see. The same holds for any function it calls in the same file. | P2, P1 |

**What counts as an effect in FUN-004** (only what is unambiguous):
- Deleting: `rm`, `rmdir`, `unlink`, `shred` and `truncate`. `find` with `-delete` also counts. `find` with `-exec`, `-execdir`, `-ok` or `-okdir` counts when followed by one of those.
- Stopping a process: `kill`, `pkill`, `killall`.
- Running code the checker cannot see: `eval`, `source`, `.`, and a command word that is not plain text (`"${cmd[@]}"`, `$tool`).
- `command -v` (a lookup), `log` and `die` are not effects. Wrappers such as `sudo` and `env` are looked through.
- A called function that itself starts with a read verb is judged on its own and is not reported again at the call.

## What was deliberately not decided or built

- **No verb-first mandate.** A noun-first helper such as `sql_in_recovery`, `largest_files` or `extension_of` stays allowed. Whether to require an approved verb first is left for a later decision, with the evidence above.
- **Writes are not in FUN-004.** Writing a temporary file is ambiguous for a verb such as `scan`, so redirects, `mv`, `cp`, `touch` and `mkdir` are not effects yet.
- **`tmp` and `temp` are not vague words.** They name something real (`remove_temp_files`), unlike `stuff`.
- **External programs are opaque.** The checker judges only what the shell shows. A function called `check_round_trip` that inserts a row through `psql` is not caught, and neither is `docker rm`. This is a known gap (standard, section 6), as with every rule that judges behaviour.

## Consequences

- `bashcheck/data/rules.json` carries the three rules and standard version 3. `docs/bash-standard.md` is regenerated from it, and its prose, the design, the test strategy and the READMEs are updated.
- The verdict header and `rules` output say "Bash standard version 3". The shared verdict sample files in `testdata/verdict/` are not changed. They are hand-made numbers for the verdict contract, and they do not describe the real standard.
- A script written to version 2 is judged by version 3. The reference corpus and the converted `pg-replication` scripts were checked and still conform.
- Shared facts live in two new modules, `bashcheck/names.py` (the word lists) and `bashcheck/effects.py` (what a function visibly does), so the rules hold no lists of their own.
- Every part of each text is a clause with a passing and a failing golden sample (decision 010): 7 for NAM-006, 5 for NAM-007 and 11 for FUN-004, 23 in all. The standard has 1,202 clauses.
- A test keeps the word lists in the code equal to the words printed in the rule texts, so the standard and the checker cannot disagree.
- `kill -0` and `kill -l` are not effects. They test for a process and list signals. `is_running` is the usual read-only name for the first of them. This was found while writing the rule.
