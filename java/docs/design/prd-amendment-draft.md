# PRD amendment draft: the Java checker (version 1.9)

<!-- toc -->

- [How to read this draft](#how-to-read-this-draft)
- [Part A. The PRD, place by place](#part-a-the-prd-place-by-place)
  - [A1. The version line](#a1-the-version-line)
  - [A2. The amendment note](#a2-the-amendment-note)
  - [A3. The table of contents](#a3-the-table-of-contents)
  - [A4. Section 1, Purpose: no change](#a4-section-1-purpose-no-change)
  - [A5. Section 4.3, Plugin and portability: no change](#a5-section-43-plugin-and-portability-no-change)
  - [A6. Section 8, the list of binaries: no change](#a6-section-8-the-list-of-binaries-no-change)
  - [A7. Section 8, the shared verdict contract: no change](#a7-section-8-the-shared-verdict-contract-no-change)
  - [A8. Section 8, the language of implementation](#a8-section-8-the-language-of-implementation)
  - [A9. Section 11, Verdict contract: no change](#a9-section-11-verdict-contract-no-change)
  - [A10. Section 14, the heading](#a10-section-14-the-heading)
  - [A11. Section 14, the new Java part](#a11-section-14-the-new-java-part)
  - [A12. Section 16, AC14](#a12-section-16-ac14)
  - [A13. Section 18, Decisions taken](#a13-section-18-decisions-taken)
  - [A14. Places that stay as they are](#a14-places-that-stay-as-they-are)
  - [A15. An optional change for Jon: AC23 and AC24](#a15-an-optional-change-for-jon-ac23-and-ac24)
- [Part B. The draft repository decision](#part-b-the-draft-repository-decision)

<!-- tocstop -->

Status: **draft for Jon Belinfante. Nothing here is approved or applied.** The PRD (`docs/prd-deterministic-standards-checker.md`) and `docs/decisions/` are not edited by this draft. Jon decided on 21 December 2026 (decision A1 of the Java standard) that the PRD is amended for Java, and approved the Java standard, version 1, on 22 December 2026. This draft is the wording he is asked to approve.

## How to read this draft

The Markdown amendment (PRD version 1.8, [Repository decision 009](../../../docs/decisions/009-markdown-flavour.md)) changed sections 1, 4.3, 8, 11, 14, 16 and 18, the header and the table of contents. Part A goes through each of those places and shows the old text and the new text, so that Jon can approve line by line. A place that needs no change is shown too, with the reason.

**The count of binaries does not change.** The PRD already names Java. Section 1 lists it among the later flavours, and section 8 lists six binaries: Bash, Dockerfile, Compose, Python, Markdown and Java. "All six" in sections 4.3, 8 and 11 therefore already includes Java. This draft does not write "seventh", and it gives Java no ordinal.

**Two placeholders are left for Jon to fill, on purpose.** `NNN` is the number of the repository decision. The decisions folder could not be listed from here, and the PRD already points at decisions up to 017, so the next free number is not known. `DATE` is the date Jon approves the amendment. Neither is guessed.

Part B is the draft repository decision, in the layout of decision 009.

## Part A. The PRD, place by place

### A1. The version line

Old (line 57):

````markdown
Version 1.8 · Approved by Jon Belinfante (v1.3, 2026-11-10; amendments v1.4 and v1.5 decided 2026-11-12, v1.6 decided 2026-11-21, v1.7 decided 2026-11-30, v1.8 decided 2026-12-18) · Author: Jon Belinfante
````

New:

````markdown
Version 1.9 · Approved by Jon Belinfante (v1.3, 2026-11-10; amendments v1.4 and v1.5 decided 2026-11-12, v1.6 decided 2026-11-21, v1.7 decided 2026-11-30, v1.8 decided 2026-12-18, v1.9 decided DATE) · Author: Jon Belinfante
````

### A2. The amendment note

A new note goes directly above the v1.8 note (line 59), as the newest. The notes in the PRD are not in date order today, and this one follows the v1.8 shape.

New (inserted before "Amended 2026-12-18 (v1.8)"):

````markdown
Amended DATE (v1.9): the Java checker. The Java flavour, already named in sections 1 and 8, is built. It judges `.java` files, needs Python 3.12 or later, judges Java 21 source without preview features, takes its kind from a `// java-kind:` comment on the first line (F7) and does not apply AC14. The number of binaries does not change. Changes: section 8 (runtime), section 14 (Java), section 16 (AC14) and section 18 (one decision). See docs/decisions/NNN-java-flavour.md.
````

### A3. The table of contents

The section 14 title changes, so its entry and its anchor change, and a Java entry is added under it.

Old (lines 34 to 38):

````markdown
- [14. Dockerfile, Compose, Python and Markdown checker specifics](#14-dockerfile-compose-python-and-markdown-checker-specifics)
  - [Dockerfile](#dockerfile)
  - [Compose](#compose)
  - [Python](#python)
  - [Markdown](#markdown)
````

New:

````markdown
- [14. Dockerfile, Compose, Python, Markdown and Java checker specifics](#14-dockerfile-compose-python-markdown-and-java-checker-specifics)
  - [Dockerfile](#dockerfile)
  - [Compose](#compose)
  - [Python](#python)
  - [Markdown](#markdown)
  - [Java](#java)
````

### A4. Section 1, Purpose: no change

Current text (line 79):

````markdown
First release: **Bash**. Later flavours: Dockerfile, Docker Compose, Python, Markdown, Java. For the Markdown flavour, "code" means the Markdown source of a document.
````

No change. Java is already listed. For the Java flavour "code" means what it says, Java source, so the sentence that v1.8 added for Markdown has no Java counterpart.

### A5. Section 4.3, Plugin and portability: no change

Current text (line 131):

````markdown
- **One verdict contract across flavours.** One plugin or pipeline step can drive all six checkers without knowing which is which.
````

No change. The six already include Java.

### A6. Section 8, the list of binaries: no change

Current text (line 198):

````markdown
- **Six independent binaries:** Bash, Dockerfile, Compose, Python, Markdown, Java. Each has its own version, hash, release cycle and golden tests.
````

No change. Java is the sixth name in the list, and the count is six.

### A7. Section 8, the shared verdict contract: no change

Current text (line 201):

````markdown
- **Shared verdict contract:** all binaries emit the same structure, so one plugin, CI job or agent loop can drive all six.
````

No change, for the same reason.

### A8. Section 8, the language of implementation

One sentence is added at the end of the last bullet of section 8, after the Markdown sentence.

Old (line 203, the last two sentences):

````markdown
The Python checker needs Python 3.12 or later and nothing else (decision 006). The Markdown checker needs Python 3.12 or later and nothing else (decision 009).
````

New:

````markdown
The Python checker needs Python 3.12 or later and nothing else (decision 006). The Markdown checker needs Python 3.12 or later and nothing else (decision 009). The Java checker needs Python 3.12 or later and nothing else (decision NNN).
````

### A9. Section 11, Verdict contract: no change

Current text (line 238):

````markdown
The one thing that must stay stable across all six binaries. Each finding carries:
````

No change. The Java checker emits the same finding fields. Its nested location stays unused (no Java rule judges code embedded in another format).

### A10. Section 14, the heading

Old (line 283):

````markdown
## 14. Dockerfile, Compose, Python and Markdown checker specifics
````

New:

````markdown
## 14. Dockerfile, Compose, Python, Markdown and Java checker specifics
````

### A11. Section 14, the new Java part

A new part goes after the Markdown part (after line 318) and before "## 15. Delivery". It follows the shape of the Python and Markdown parts.

New:

````markdown
### Java

- **Files judged.** Every Java source file with the suffix `.java` that the caller names, read as one ordinary compilation unit. A `module-info.java` file fails the parse rule and is out of scope. Two rules compare the file's name and folder with what the file declares (STRUCT-008 and STRUCT-009), and a `package-info.java` file is exempt from the two rules about its top-level type. Apart from these, the checker never reads a file's name to decide whether a rule applies.
- **Baseline.** The checker runs on Python 3.12 or later and judges Java 21 source without preview features. Source written for a later release is accepted where it uses no syntax newer than Java 21. A file that uses newer or preview syntax fails under its own rule on every interpreter, so no interpreter gives a different verdict. Judging the newer syntax would be a tool release.
- **Parser.** The checker has its own lexer and parser for Java, using the standard library only. It reads one file at a time and never compiles, runs, loads or evaluates it. It reads no class path, follows no import, opens no other file, and needs no Java installation. No rule depends on the interpreter's Unicode data, so the output is identical on every supported interpreter.
- **Kinds.** A file declares its own kind on its first line: `// java-kind: application`, `library` or `test` (F7). The checker never infers it. A file without a valid declaration fails under its own rule, and only the rules for every kind are judged on it.
- **Suppression is banned.** A comment that silences another tool (`NOPMD`, `NOSONAR`, `CHECKSTYLE:OFF`, `noinspection`, a formatter-off comment) fails under its own rule, and so does an annotation that silences the compiler or an analyser (`@SuppressWarnings`, `@SuppressFBWarnings`) (F5).
- **The checker is outside its own standard.** The checker is written in Python, so the Java standard does not apply to it (AC14).
- **The standard is the Java standard** in `java/docs/java-standard.md`. It judges how the code is written, not whether it compiles or works. It leaves indentation, blank lines, spacing and wrapping to a formatter (google-java-format, at its default column limit of 100).
````

### A12. Section 16, AC14

Old (line 353):

````markdown
- AC14. The checker passes its own standard where the standard applies to its implementation language (dogfooding), or this is recorded as not applicable. It applies to the Python checker. It does not apply to the Markdown checker, which is written in Python, outside the Markdown standard.
````

New:

````markdown
- AC14. The checker passes its own standard where the standard applies to its implementation language (dogfooding), or this is recorded as not applicable. It applies to the Python checker. It does not apply to the Markdown checker or the Java checker, which are written in Python, outside the Markdown and Java standards.
````

The reason is read from the AC14 wording itself: the test is whether the standard applies to the checker's implementation language. The Java checker is written in Python, and the Java standard judges Java.

### A13. Section 18, Decisions taken

A new row goes after the "Markdown checker" row (line 407) and before "Runtime on the target machine".

Old (line 407, for the place):

````markdown
| Markdown checker | A sixth flavour, for `.md` files. It needs Python 3.12 or later, judges CommonMark 0.31.2 narrowed, has one kind of file (F7 does not apply) and does not apply AC14 (decision 009). |
````

New row, added directly below it:

````markdown
| Java checker | A flavour for `.java` files, already named in the product structure. It needs Python 3.12 or later, judges Java 21 source without preview features, takes its kind from a `// java-kind:` comment on the first line (F7) and does not apply AC14 (decision NNN). |
````

The Markdown row says "A sixth flavour" and is not edited. This draft leaves that wording alone and raises the point (see the report to Jon).

### A14. Places that stay as they are

| PRD place | Why it needs no change |
| --- | --- |
| F7 (section 9) | It already requires a file to declare its own kind. The Java kind line is an instance of it. |
| Section 10, Parsers bullet | It binds a flavour written in Python to the standard library and to identical output on every supported interpreter. Decision 009 relied on the same words for Markdown. |
| Section 11, unparseable input | It already says input the checker cannot parse is a failure with its own rule. STRUCT-001 is that rule. |
| Section 12, configuration | Thresholds only. The Java standard has three tunable numbers (`max_file_lines`, `max_class_methods`, `max_class_fields`) and nothing that switches or reshapes a rule. |
| Section 15, Delivery | It is written per flavour. |
| AC15 | It names Python 3.9 only for the Bash checker. |
| Section 19, open question 1 | Section 8 now states the Java runtime, as it does for the others. The question says each flavour states its own. |

### A15. An optional change for Jon: AC23 and AC24

AC23 (a file declares its own profile) and AC24 (newer syntax fails the same way on every interpreter) sit under the heading "Python checker (when built)". The Java checker meets both in the same way: a file declares its kind (STRUCT-003), and newer syntax fails under STRUCT-001 or STRUCT-002. Version 1.8 did not widen these for Markdown, which has neither. Jon decides whether to widen them for Java. The recommendation is to widen them, so that the PRD states the two behaviours as testable criteria for both flavours that have them. If he does not, this item is dropped and nothing else in this draft changes.

If applied, the table of contents changes too.

Old (line 48, in the table of contents):

````markdown
  - [Python checker (when built)](#python-checker-when-built)
````

New:

````markdown
  - [Python and Java checkers (when built)](#python-and-java-checkers-when-built)
````

Old (section 16, lines 363 to 365):

````markdown
### Python checker (when built)
- AC23. A file declares its own profile, and the checker never infers it. A file without a valid declaration fails under its own rule, and only the rules for every profile are judged on it.
- AC24. A file that uses syntax newer than the baseline fails under the same rule, with the same result, on every supported interpreter version.
````

New:

````markdown
### Python and Java checkers (when built)
- AC23. A file declares its own profile (Python) or kind (Java), and the checker never infers it. A file without a valid declaration fails under its own rule, and only the rules for every profile or kind are judged on it.
- AC24. A file that uses syntax newer than the baseline fails under the same rule, with the same result, on every supported interpreter version.
````

If applied, the amendment note in A2 and the table in Part B each gain "section 16 (AC14, AC23 and AC24)".

## Part B. The draft repository decision

This is the text of `docs/decisions/NNN-java-flavour.md`, in the layout of decision 009. It is a draft: it is not saved there, and it is not agreed.

````markdown
# Repository decision NNN. The Java flavour, and the PRD amendment it needs

<!-- toc -->

- [Decision](#decision)
- [PRD changes](#prd-changes)
- [Why](#why)
- [Consequences](#consequences)

<!-- tocstop -->

Status: **agreed by Jon, DATE, and applied as the Product Requirements Document (PRD) v1.9.** It follows [Repository decision 009](009-markdown-flavour.md), which did the same for Markdown, and [Repository decision 006](006-python-flavour.md), which did the same for Python.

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
| Header and amendment notes | Version 1.9, decided DATE. |
| Table of contents | The section 14 title and anchor, and a Java entry. |
| Sections 1, 4.3 and 11, and the count in section 8 | No change. Java was already named, and "six" already includes it. |
| Section 8, language of implementation | The Java checker needs Python 3.12 or later. |
| Section 14 | A new "Java" part: the files judged, the baseline, the parser, the kinds, no suppression, the checker outside its own standard, and the standard. The section is now "Dockerfile, Compose, Python, Markdown and Java checker specifics". |
| Section 16 | AC14 records that it does not apply to the Java checker. |
| Section 18 | One decision: the Java checker. |

No other section changes. Section 10 already requires a flavour written in Python to give identical output on every supported interpreter, and section 11 already says how a file that cannot be parsed is judged.

## Why

The Java flavour needs a runtime on the target machine, a way to choose its kind of file, and a statement of which Java it judges, and the PRD did not say them. A Java file can be an application, a library or a test, and the rules differ, so F7 applies: the file declares its kind, and the verdict stays a function of the file alone. The parser is the checker's own, because a compiler would make the verdict depend on a Java installation and would run code the checker never has to run. The checker is written in Python, so the Java standard cannot judge it, which is the reason AC14 gives for Markdown too. The PRD is authoritative, so the build was held against a draft until Jon decided.

## Consequences

- The design and test strategy of the Java checker rest on this decision.
- Every later change to the Java rules follows the same route as the other flavours: Jon's approval and a changelog entry.
- Support for syntax newer than Java 21 is a tool release, with its own standard version and changelog entry.
- A `module-info.java` file fails under STRUCT-001 until a later release judges it.
````
