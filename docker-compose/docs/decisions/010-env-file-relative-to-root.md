# 010. The env file is named relative to the root

Status: **agreed by Jon, 16 November 2026**; built in phase 2. Amends decision 007 on where the env file is named.

## Decision

1. `--env-file` is a path relative to `--root`, like the checked files.
2. The env file must be inside the root. Outside the root, missing or unreadable is exit 2.

## Why

Decision 007 required the env file but did not say where it is named. A path relative to the current directory would make the output depend on where the command runs, which breaks the determinism rule (AC2 of the Product Requirements Document (PRD)). Using the root gives the same rule for every input and keeps the path in the verdict header the same on every machine.

## Consequence

A user who keeps the env file outside the Compose project must move or copy it into the root.

Decision 013 (19 November 2026) amended this decision: the checker finds the env file beside each file, and `--env-file` overrides it. The path is still relative to the root and inside it.
