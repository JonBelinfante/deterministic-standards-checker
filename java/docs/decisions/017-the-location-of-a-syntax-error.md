# Java decision 017. The location of a syntax error

Status: **decided by Jon on 30 December 2026**, in the audit of the checker against its design and the constitution. It is a recorded exception to the constitution for version 0.1.0. Amended in part on 30 December 2026 by Java decision 020: a `module-info.java` that reads as a module declaration no longer fails, so the second bullet of "Why" now describes a broken one only.

## Decision

A file that does not parse fails JAV-STRUCT-001 at line 1, column 1, with a detail that names the kind of error and no line. This stands for 0.1.0, as Java decision 005 and Java decision 008 say. It is an exception to principle P8 (Observable), which asks that every finding name its exact location.

## Why

- The parser's error holds only a kind (`ParseError.kind`) and never a position. A position would depend on where speculative parsing gave up, and the checker must give the same bytes on every supported Python version (PRD AC1 and AC24).
- Some errors have no one line to name: the nesting limit (Java decision 008) and a `module-info.java`.
- The fix text of STRUCT-001 already says that the finding does not name the line and that a Java 21 compiler run on the file does. The checker itself never runs a compiler (Java decision 007).

## What it costs

A reader with a broken file must run a Java compiler to find the line. Every other finding of the checker names its line and column.

## What would end the exception

A later version may report the position of the first token that the parser could not use. That is a change to the text and the fix of STRUCT-001, so it needs Jon's approval, a new freeze of the STRUCT-001 samples, which all expect 1:1, a changelog entry and a test that the position is the same on every supported Python version.
