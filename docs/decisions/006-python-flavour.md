# Repository decision 006. The Python flavour, and the PRD amendment it needs

<!-- toc -->

- [Decision](#decision)
- [PRD changes](#prd-changes)
- [Why](#why)
- [Consequences](#consequences)

<!-- tocstop -->

Status: **agreed by Jon, 30 November 2026, and applied as the Product Requirements Document (PRD) v1.7.**

## Decision

1. **The Python standard is approved** as drafted: 189 rules in 23 families (`python/docs/python-standard.md`).
2. **The Python checker needs Python 3.12 or later** and judges Python 3.12 source. The Bash, Compose and Dockerfile checkers stay at 3.9.
3. **A file declares its own profile** with `# python-kind: script`, `library` or `test` (STRUCT-009). This follows F7 and the Bash and Compose precedent, and replaces the caller naming the profile (Python decision 003, amended).
4. **The checker meets its own standard.** AC14 was "not applicable" to the other three flavours, because the Python they are written in is outside their standards. It applies to the Python checker.
5. **The three older checkers stay outside the Python standard** in version 1. They run on Python 3.9 and use syntax the standard bans.
6. **The names follow the other flavours:** package `pythoncheck`, rule prefix `PYT-`, release tag `python-vX.Y.Z` and Claude plugin `python-standard`.

## PRD changes

| PRD place | Change |
| --- | --- |
| Header and amendment notes | Version 1.7, decided 30 November 2026. |
| Section 8, language of implementation | The Python checker needs Python 3.12 or later. |
| Section 14 | A new "Python" part: baseline, parser, profiles, suppression comments, the checker's own standard. The section is now "Dockerfile, Compose and Python checker specifics". |
| Section 16 | AC14 says it applies to the Python checker. AC23 (the file declares its profile) and AC24 (newer syntax fails the same way on every interpreter) are new. |
| Section 18 | Two decisions: the Python checker, and its own standard. |

No other section changes. Section 10 already requires a Python flavour to give identical output on every supported interpreter.

## Why

The Python flavour parses with the interpreter that runs it, so the judged version and the running version must be the same, or two interpreters could give two verdicts. A declared profile keeps the verdict a function of the file alone. The checker is written in Python, so a Python standard that it fails would be hard to defend.

## Consequences

- The design and test strategy of the Python checker are built on this decision.
- Every later change to the Python rules follows the same route as the other flavours: Jon's approval and a changelog entry.
