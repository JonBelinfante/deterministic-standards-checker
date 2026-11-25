# 009. LAY-002 tells constants from the environment block by shape

Status: accepted by Jon Belinfante, 10 November 2026. A standards decision.

## Context

The approved definition of LAY-002 (decision 007, item 6) names the groups of top-level statements. An earlier version told "environment block" from "other constants" by a list of three names (`SCRIPT_NAME`, `INTEGER_PATTERN`, `RUN_LOG`); every other `readonly` went to the environment block.

## Decision

A top-level `readonly NAME="${NAME:-...}"` (or `${NAME:?...}`) is the environment block. Any other `readonly`, such as `readonly EXIT_NOT_FOUND=3`, is an "other constant". It belongs to a separate group, so one blank line separates the two. The line that reads a configuration file, and any statement that is not a named command, sit with the environment block. This is what the Python checker does.

## Consequences

- A script that places a plain `readonly` constant directly under the environment block with no blank line now fails LAY-002. The standard's wording supports the Python reading: it lists the environment block and "the other constants and state declarations" as separate groups.
