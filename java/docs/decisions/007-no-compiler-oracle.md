# Java decision 007. No compiler is the oracle

Status: **taken by Jon (standard decision A7, 21 December 2026; Repository decision 010, item 7). What replaces the oracle is proposed with the design, 22 December 2026, for Jon. Approved by Jon with the design on 22 December 2026.**

## Decision

1. No `javac`, `JavacTask` or other compiler or parser for Java is run, in the checker, in its tests, in CI or in development. No Java installation is needed to build or test it.
2. No second implementation stands in for an oracle either: Checkstyle, a Java parser library or a JVM is not run to check the parser or the FUNC-001 count.
3. Four things take its place, and the test strategy says what each proves:
   - **JLS-derived tests**, written by the test author in their own words from the grammar of the specification: a table of cases for every production, accepted and refused, and a test that fails when a production in `tests/data/jls-productions.txt` has no case.
   - **Structural checks that need no oracle**: the tokens and comments rebuild the file byte for byte, every token is consumed by exactly one node, and a file read again after harmless layout changes (extra white space and blank lines, CR LF line ends) gives the same tree.
   - **The corpus** of whole files in `corpus/`.
   - **The real files**: the 1,332 proxy files must parse with no false failure (`make py-real`), and the 207 held-back files are opened once, at validation (V-1).
4. The test strategy states the gap in plain words: a parser that accepts too much cannot be caught this way.

## Why

Jon's decision. The PRD asks that the verdict depend on no Java installation. An oracle would be a second thing to ship, pin and trust in CI.
