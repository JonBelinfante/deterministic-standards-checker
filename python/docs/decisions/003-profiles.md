# Python decision 003. Three profiles, declared by the file

Status: **agreed by Jon, 29 November 2026** (design decision A2); **amended by Jon, 30 November 2026**: the file declares the profile, and the caller no longer names it, to follow F7 as Bash and Compose do.

## Decision

The file declares its profile in a header comment, `# python-kind: script`, `library` or `test` (STRUCT-009). The checker never infers it from the file name, the imports or a `__main__` guard (F7). Each rule says in which profiles it applies (S, L, T, or all). The caller still chooses the binary (constraint 9).

## Why

What is right differs by use. A library declares `__all__` and does not print. A script prints and has a `main()`. A test asserts and needs no docstrings or annotations. One rule set would either weaken the library rules or fail every script, and a guess at the profile would make the verdict depend on a heuristic. A declaration in the file keeps the verdict a function of the file alone.

## Consequences

- The profile is in the verdict header, so a verdict states what it was judged against.
- A profile selects which rules apply. It is not a configuration switch: the sets are fixed in the binary (constraint 3).
- A file with no valid declaration fails STRUCT-009, and only the rules for all profiles are judged on it. No flag is needed.
