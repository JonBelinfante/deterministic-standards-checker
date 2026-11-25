# Dockerfile decision 004. No configuration

Status: **agreed by Jon, 21 November 2026.** The same decision as Compose decision 004.

## Decision

The Dockerfile checker has no `--config` and no thresholds. Every limit in the standard (five commands in a `RUN`, the major.minor tag, the list of sensitive words) is written into the rules and the standard, and changes only by a new version of the standard (a release), never by a setting. The Product Requirements Document (PRD) allows numeric thresholds (F10, AC5, AC8). The Dockerfile flavour uses none, so there is nothing to tune and nothing to leak between machines.

## Why

Each limit has a reason in the standard. Two teams with different limits would reach different verdicts on the same file. The checker exists to prevent exactly that. If a limit is wrong, the fix is a release (PRD section 12).

## Consequence

AC5 and AC8 hold trivially: the only input besides the file is the root. A test shows that the command line accepts no option that names a rule or a limit.
