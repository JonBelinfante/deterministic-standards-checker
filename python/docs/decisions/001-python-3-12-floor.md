# Python decision 001. The Python flavour judges and runs on 3.12 or later

Status: **agreed by Jon, 29 November 2026** (design decision A1).

## Decision

The Python checker needs Python 3.12 or later to run, and judges code written for 3.12 or later. The Bash, Compose and Dockerfile checkers stay at 3.9.

## Why

- The standard can require current syntax (parenthesised `with`, `match`, `X | Y` types, `type` aliases) without carrying 3.9 workarounds.
- The checker parses with the standard library `ast` of the version it runs on, so the version it judges and the version it runs on must be the same. Two versions would give two grammars, and the same file could get two verdicts (constraint 1).
- A single floor keeps the rules free of version switches (constraint 3).

## Consequences

- A file that uses syntax newer than the running Python fails to parse and fails under its own rule (F4).
- The output must be identical on 3.12, 3.13 and 3.14. The checker's own pinned lists (for example the standard-library module list) are used, never the running interpreter's.
- The Python flavour has its own CI matrix; the other three are not affected.
