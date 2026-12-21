# 017: An optional, durable trail of every rule execution

<!-- toc -->

- [Context](#context)
- [Decision](#decision)
- [Amendments (approved and made 12 November 2026)](#amendments-approved-and-made-12-november-2026)
- [What the build settled that the design left open](#what-the-build-settled-that-the-design-left-open)
- [Consequences](#consequences)

<!-- tocstop -->

Date: 12 November 2026. Approved by Jon Belinfante, who also approved every amendment below. It was **built** the same day, with its tests. The Product Requirements Document (PRD) and the constitution were amended on 12 November 2026 (PRD v1.5).

## Context

Constitution P8 is headed "Observable: every run leaves a trail". For scripts it asks for a record of every run, a trail for audit, and diagnosis without re-running. For the checker itself it settles for the verdict: "every finding names its rule, principle, exact location and reason". The verdict does say which rules applied and which did not apply to each file. It does not say why a rule did not apply, and it does not tie the result to the exact bytes and rule text that produced it. The checker also keeps nothing. The caller must save the verdict, and a run that stops (exit 3) leaves only a line on standard error.

The owner wants an optional durable per-rule trail, for **lineage** (what produced this result), **proof of behaviour** (each rule really ran, and did what it should) and **audit** (someone later can check it).

## Decision

- Add an **optional trail**: a record of every rule execution on every file, written only when the caller asks (`--trail FILE`). Without the option nothing changes: the verdict and its exit codes are byte-identical to today's.
- The trail is **a view of the same verdict object**, like the text and JavaScript Object Notation (JSON) forms, so it cannot disagree with the verdict.
- It contains **no time, host, user, environment or absolute path**. Two runs of the same inputs give the same trail byte for byte, so the trail itself is deterministic and can be compared.
- It carries **lineage**: the Secure Hash Algorithm 256 (SHA-256) of each input file, the hash of the rule catalogue, and the versions and thresholds in force.
- A rule that did not apply says **why**: `outside-tier`, `no-tree` (the file does not parse) or `nothing-to-check`.
- It is written only after a **complete** run. A run that ends with exit 3 writes no trail, because what it would hold depends on how fast the machine was.
- A trail that cannot be written is an **error (exit 2)**, even if the verdict is a pass: a caller who asked for an audit record must not believe they have one.

## Amendments (approved and made 12 November 2026)

| Document | Change | Status |
| --- | --- | --- |
| PRD section 9 | New requirement F11: on request, write the trail to the one file the caller names; otherwise write nothing | Made (v1.5) |
| PRD section 10 | The trail holds no time, host, user, environment value or absolute path. | Made (v1.5) |
| PRD section 11 (verdict contract) | The optional trail is described: its contents, its lineage and when it is written. It never changes the verdict or the exit code. | Made (v1.5) |
| PRD section 18 (verdict storage) | The trail is the one file the checker writes, and only the one the caller names. | Made (v1.5) |
| PRD AC3 | "No files outside the declared inputs" becomes "and, when asked, the one trail file, the only file it writes" | Made (v1.5) |
| PRD AC22 | New: one record for every rule on every file, agreeing with the verdict, nothing machine-dependent, no change to the verdict, no file written without the request | Made (v1.5) |
| Constitution P8, last paragraph | The paragraph says the trail exists. The principle and its four ends are unchanged, so the constitution stays at version 1. | Made |
| `tests/test_architecture.py` | `hashlib` joins the allowed standard-library modules, for the module that hashes | Done, differently: no allow-list was widened. A new test lets only `sources`, `catalogue` and `trail` import `hashlib`, and lets `trail` import only `verdict`. |
| `tests/test_safety.py` | Opening for write is allowed for the one named trail file and nothing else | Done: `tests/test_trail.py` records what is opened for writing. Without `--trail` nothing is opened for writing; with it, only the named file is. |

## What the build settled that the design left open

- `--trail FILE` is an option of `check`. It is checked first: the file may not be one of the inputs and its folder must exist (exit 2, before any work). An old trail is removed before the work starts.
- The trail is written before the verdict is printed. If it cannot be written the run is exit 2 and prints no verdict.
- `no-tree` is given to any rule that is not applicable on a file that does not parse, whatever the rule's class, so that no rule class has to change.
- A write that fails part-way removes the file, so the trail is whole or absent.
- The checker version is still 0.2.0; the change is listed as unreleased in the changelog.

## Consequences

- Design: `bash-checker-solution-design.md`, section 8.3. Tests: `bash-checker-test-strategy.md`, section 8.2.
- The checker meets P8 for itself in full. Every run can leave a trail. Nobody has to re-run to see which rules ran.
- A release can ship an **evidence pack**: the trail of the comfort corpus with its checksum, showing all 160 rules ran on the reference scripts.
- Cost: about 160 lines for each file checked. A thousand files give about 160,000 lines. That is why the trail is optional.
