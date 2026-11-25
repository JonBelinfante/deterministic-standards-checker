# Dockerfile decision 003. Independent of Bash and Compose

Status: **agreed by Jon, 21 November 2026.** The same decision as Compose decision 001, for the third flavour.

## Decision

1. The Dockerfile checker (`docker/`, package `dockerfilecheck`) has its own copy of every module it needs: the orchestrator, verdict, catalogue, deadline, source reader and command line follow the pattern of the Bash and Compose checkers, but the code is its own. It never imports `bashcheck` or `composecheck`, and nothing under `bash/` or `docker-compose/` changes for it.
2. What is shared is the specification only: the constitution, the Product Requirements Document (PRD), the verdict contract (rule ID, principle, location, reason, fix, result), the exit codes (0, 1, 2, 3), the per-file time limit, and the shape of `rules.json`.
3. A test (`test_architecture.py`) fails on any import of another flavour's package.
4. Its tags are `dockerfile-vX.Y.Z`. Its decisions are in `docker/docs/decisions/`, and its workflows are `dockerfile-test.yml` and `dockerfile-release.yml`. Another flavour's change therefore starts no release or test run.

## Why

A change to one checker cannot break another, each has its own version and checksum (PRD section 8), and a reader of one flavour need not read the others. The cost is repetition of a few small modules; the Compose flavour showed it is manageable.

## Consequence

A fix to a shared pattern (for example the deadline) is made three times, once per flavour, and noted in each CHANGELOG.
