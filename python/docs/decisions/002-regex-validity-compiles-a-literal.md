# Python decision 002. RE-004 may call `re.compile` on a literal pattern

Status: **agreed by Jon, 29 November 2026** (design decision A4).

## Decision

To judge whether a regular expression is valid (RE-004), the checker calls `re.compile` on a pattern that is a string literal in the source, and on nothing else.

## Why

A pattern is data. `re.compile` parses it and runs none of the checked code, so the input is still never executed, sourced or evaluated (constraint 5, F9, AC12). The alternative, writing a second regex parser, is more code with more ways to disagree with Python.

## Limits

- Only a literal. An f-string, a variable or a call result is not compiled.
- The result is deterministic for a given Python version, and decision 001 fixes the versions.
- Compiling does not match, so a catastrophic pattern costs nothing here. The 5-second per-file limit (Bash decision 015) still applies.
- A test proves that a hostile pattern is inert (AC12).
