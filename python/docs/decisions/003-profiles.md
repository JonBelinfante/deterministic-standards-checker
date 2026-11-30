# Python decision 003. Three profiles, named by the caller

Status: **agreed by Jon, 29 November 2026** (design decision A2).

## Decision

The caller names one profile per run: `script`, `library` or `test`. The checker never infers it from the file name, the imports or a `__main__` guard (constraint 9, F7). Each rule says in which profiles it applies (S, L, T, or all).

## Why

What is right differs by use. A library declares `__all__` and does not print. A script prints and has a `main()`. A test asserts and needs no docstrings or annotations. One rule set would either weaken the library rules or fail every script, and a guess at the profile would make the verdict depend on a heuristic.

## Consequences

- The profile is in the verdict header, so a verdict states what it was judged against.
- A profile selects which rules apply. It is not a configuration switch: the sets are fixed in the binary (constraint 3).
- No profile means no run (exit 2), as with the Dockerfile target.
