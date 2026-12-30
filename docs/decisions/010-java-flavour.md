# Repository decision 010. The Java flavour, and the PRD amendment it needs

<!-- toc -->

- [Decision](#decision)
- [PRD changes](#prd-changes)
- [Why](#why)
- [Consequences](#consequences)

<!-- tocstop -->

Status: **agreed by Jon, 2026-12-22, and applied as the Product Requirements Document (PRD) v1.9.** It follows [Repository decision 009](009-markdown-flavour.md), which did the same for Markdown, and [Repository decision 006](006-python-flavour.md), which did the same for Python.

## Decision

1. **A Java flavour is built.** The names are: package `javacheck`, rule prefix `JAV-`, file suffix `.java`, release tag `java-vX.Y.Z` and Claude plugin `java-standard`. Java was already named in the PRD as a later flavour, so the number of binaries stays at six.
2. **The Java standard is approved** as written: version 1, 108 rules in 18 families (`java/docs/java-standard.md`), approved by Jon on 22 December 2026.
3. **The checker needs Python 3.12 or later** and uses the standard library only.
4. **It judges Java 21 source without preview features.** Source written for a later release is accepted only where it uses no syntax newer than Java 21. Newer syntax fails under its own rule, on every interpreter, and judging it is a tool release.
5. **A file declares its own kind** on its first line, with `// java-kind: application`, `library` or `test` (F7). The checker never infers it. A file without a valid declaration fails under its own rule, and only the rules for every kind are judged on it.
6. **AC14 is not applicable.** The checker is written in Python, which is outside the Java standard.
7. **No compiler is run, and the checker never runs or loads the input.** The checker has its own lexer and parser. No `javac` or other compiler is run, in the checker or in its development: the parser is judged by its own tests and by real files. No class path is read and no import is followed.
8. **Every `.java` file the caller names is in scope**, as one ordinary compilation unit. A `module-info.java` file fails the parse rule and is out of scope. The caller chooses the checker, and the checker never reads a file's name to decide whether a rule applies, except for the comparison of a file's name and folder with what it declares and the exemption of `package-info.java` (STRUCT-007 to STRUCT-009).

## PRD changes

| PRD place | Change |
| --- | --- |
| Header and amendment notes | Version 1.9, decided 2026-12-22. |
| Table of contents | The section 14 title and anchor, and a Java entry. |
| Sections 1, 4.3 and 11, and the count in section 8 | No change. Java was already named, and "six" already includes it. |
| Section 8, language of implementation | The Java checker needs Python 3.12 or later. |
| Section 14 | A new "Java" part: the files judged, the baseline, the parser, the kinds, no suppression, the checker outside its own standard, and the standard. The section is now "Dockerfile, Compose, Python, Markdown and Java checker specifics". |
| Section 16 | AC14 records that it does not apply to the Java checker. AC23 and AC24 are widened from the Python checker to the Python and Java checkers. |
| Section 18 | One decision: the Java checker. |

No other section changes. Section 10 already requires a flavour written in Python to give identical output on every supported interpreter, and section 11 already says that a file that cannot be parsed fails under its own rule. Section 11 also says that rules that work on raw text still run on such a file. The Java standard does not use that sentence: a file that does not parse is judged by STRUCT-001 alone, as the Python standard does (Jon, 22 December 2026).

## Why

The Java flavour needs a runtime on the target machine, a way to choose its kind of file, and a statement of which Java it judges, and the PRD did not say them. A Java file can be an application, a library or a test, and the rules differ, so F7 applies: the file declares its kind, and the verdict stays a function of the file alone. The parser is the checker's own, because a compiler would make the verdict depend on a Java installation and would run code the checker never has to run. The checker is written in Python, so the Java standard cannot judge it, which is the reason AC14 gives for Markdown too. The PRD is authoritative, so the build was held against a draft until Jon decided.

## Consequences

- The design and test strategy of the Java checker rest on this decision.
- Every later change to the Java rules follows the same route as the other flavours: Jon's approval and a changelog entry.
- Support for syntax newer than Java 21 is a tool release, with its own standard version and changelog entry.
- A `module-info.java` file fails under STRUCT-001 until a later release judges it.
