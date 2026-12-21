# Repository decision 009. The Markdown flavour, and the PRD amendment it needs

<!-- toc -->

- [Decision](#decision)
- [PRD changes](#prd-changes)
- [Why](#why)
- [Consequences](#consequences)

<!-- tocstop -->

Status: **agreed by Jon, 18 December 2026, and applied as the Product Requirements Document (PRD) v1.8.** It follows [Repository decision 006](006-python-flavour.md), which did the same for Python.

## Decision

1. **A Markdown flavour is built**, as a dry run of the agent-built method. The names are: package `markdowncheck`, rule prefix `MKD-`, file suffix `.md`, release tag `markdown-vX.Y.Z` and Claude plugin `markdown-standard`.
2. **The Markdown standard is approved** as drafted and amended: 17 rules in four families (`markdown/docs/markdown-standard.md`).
3. **The checker needs Python 3.12 or later** and uses the standard library only.
4. **It judges CommonMark 0.31.2, narrowed** to ATX headings, backtick fences, no raw HTML, no link reference definitions and no GFM tables. Each banned construct fails under its own rule.
5. **There is one kind of file.** No file declares a kind, and F7 is not applicable (decided by Jon, 18 December 2026): there is nothing to declare, and the `.md` suffix is used only by the caller to choose the checker.
6. **AC14 is not applicable.** The checker is written in Python, which is outside the Markdown standard.
7. **Every `.md` file is in scope**, issue and pull-request templates and `LICENSE.md` included. Files of other types are not covered, and the checker never reads a file's name to decide whether a rule applies.

## PRD changes

| PRD place | Change |
| --- | --- |
| Header and amendment notes | Version 1.8, decided 18 December 2026. |
| Section 1 | The later flavours add Markdown. For the Markdown flavour, "code" means the Markdown source of a document. |
| Section 8 | Six independent binaries, adding Markdown. The Markdown checker needs Python 3.12 or later. |
| Sections 4.3 and 11 | "All six" checkers and binaries share one verdict contract. |
| Section 14 | A new "Markdown" part: the files judged, the baseline, the parser, one kind of file, no suppression comments, and the standard. The section is now "Dockerfile, Compose, Python and Markdown checker specifics". |
| Section 16 | AC14 records that it does not apply to the Markdown checker. |
| Section 18 | One decision: the Markdown checker. |

No other section changes. Section 10 already requires a Python flavour to give identical output on every supported interpreter, and section 11 already says how a file that cannot be parsed is judged.

## Why

The Markdown flavour is a sixth binary, so the PRD's list of binaries, its runtime and its section of specifics were out of date. A Markdown file is documentation, not code, so the PRD's word "code" needed a sentence. Markdown has one kind of file and no comment syntax the dialect allows, so F7 has nothing to require. The PRD is authoritative, so the build was held against a draft until Jon decided.

## Consequences

- The design and test strategy of the Markdown checker rest on this decision.
- Every later change to the Markdown rules follows the same route as the other flavours: Jon's approval and a changelog entry.
- The flavour is a dry run. If Jon later removes it, a further version of the PRD reverts this amendment; this one is not edited.
