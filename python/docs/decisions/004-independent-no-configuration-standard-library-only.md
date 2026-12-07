# Python decision 004. Independent of the other flavours, no configuration, standard library only

<!-- toc -->

- [Decision](#decision)
- [Why](#why)
- [Consequences](#consequences)

<!-- tocstop -->

Status: **agreed by Jon, 30 November 2026**, with the design and test strategy (version 1.0).

## Decision

1. **The Python checker is independent.** It has its own copy of every module it needs. It never imports `bashcheck`, `composecheck` or `dockerfilecheck`. Only the specification is shared (as in Compose decision 001 and Dockerfile decision 003).
2. **There is no configuration.** There is no `--config`, no thresholds file and no rule switch. Every number is fixed in the checker and listed in the standard (PRD section 12). A rule that is wrong is fixed by a new release.
3. **The checker uses the Python standard library only.** It parses with `ast` and `tokenize` and wraps them in its own modules. It has no third-party package at run time or at build time.
4. **The caller chooses the binary.** The checker never guesses the kind of file. The file declares its profile (Python decision 003).

## Why

A shared module would tie the release of one flavour to another. Configuration would let the same file pass in one project and fail in another, which breaks the idea of one house standard. A third-party parser would add a dependency that the checksum and the single file cannot cover.

## Consequences

- The three release-tool copies grow to four, and `tools/test_drift.py` must cover the fourth.
- The checker's size is a cost we accept, because the other flavours accepted it.
