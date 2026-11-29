# 001. The Compose checker is independent of the Bash checker

<!-- toc -->

- [Decision](#decision)
- [What is shared](#what-is-shared)
- [Why](#why)
- [Consequences](#consequences)

<!-- tocstop -->

Decided: 17 November 2026, by Jon Belinfante.

## Decision

The Docker Compose checker shares no code with the Bash checker and does not import, call or depend on it. It has its own copy of everything it needs: the catalogue loader, rule base classes, orchestrator, verdict, command line, deadline and trail. The Bash code, tests, data and tools are not changed to serve the Compose flavour.

## What is shared

Only the specification, so the two checkers behave the same to a user:

- the constitution and the Product Requirements Document (PRD);
- the verdict contract (rule identifier (ID), principle, location, plain reason, pass or fail; header with checker name, checker version, constitution version and inputs);
- the exit codes (0 conforms, 1 does not, 2 usage or input error, 3 the checker did not run);
- the shape of `rules.json` (the same ten fields per rule), so a reader of one catalogue can read the other.

## Why

Each flavour is its own single self-contained file (PRD acceptance criteria AC15, AC17; constraint 7). Coupling would let a Compose change break a released, proven Bash checker. A copy costs a little duplication; a shared module costs the freedom to change either one.

## Consequences

- Fix a pattern that both flavours use in both places, on purpose.
- Extracting a shared module is possible later only by a new decision, and only if the Bash checker stays byte-identical in behaviour.
- The Compose flavour is released, versioned and tested on its own.
