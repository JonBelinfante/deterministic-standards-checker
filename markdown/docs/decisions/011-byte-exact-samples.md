# Markdown decision 011. Samples whose bytes text cannot hold

Status: **proposed with the design, 17 December 2026, for Jon. Not approved.** This is a gap in the build process, not in the precedents of the checker.

## The question

FILE-001 needs samples that are not UTF-8, and FILE-002 needs samples with a CR. The clause author and the corpus author have no shell and write with the `Write` tool, which writes text: it cannot write bytes that are not UTF-8, and a CR or a byte order mark may not survive. `corpus_lint` requires a failing corpus file for every rule.

## Recommendation

A small flavour tool, `markdown/tools/write_bytes.py` (`make py-bytes`), writes such files from hexadecimal. An author lists them in a `bytes.json` beside them: one in a rule's golden folder (`testdata/golden/MKD-FILE-001/bytes.json`) and one in `corpus/`, each mapping a path to its bytes in hexadecimal. The author still writes the `.expected` file and the clause, as for any sample. `python3.12 -B -m tools.write_bytes --check` (run from `markdown/`) fails if a written file differs from its entry, and `tests/test_bytes.py` runs that check, so the files and their entries cannot drift.

The orchestrator runs `make py-bytes` after the author finishes. For a rule family the order is `clause_check`, then `make py-bytes`, then `make py-clauses` (which stops on a missing sample), then `golden_lint` and the freeze. For the corpus it is `make py-bytes`, then `corpus_lint`. That is a step the runbook (`.claude/skills/build-flavour/SKILL.md`) does not have yet.

`golden_lint` reads samples as bytes, so a sample that is not UTF-8 does not trouble it.

## Requirements

AC4 (line endings and encodings handled by a tested rule) and AC6 (a passing and a failing golden case for every rule) both need these samples.

## Why

The authors keep their barriers (no shell, no checker code), and the bytes are recorded in a form a person can review. A `.json` file is not a sample, because samples end in `.md`.

## Option not recommended

The orchestrator writes these files by hand. The runbook forbids it to write samples.
