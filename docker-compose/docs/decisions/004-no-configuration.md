# 004. No configuration file or option for the Compose checker

Status: **agreed by Jon, 15 November 2026** (follows the Product Requirements Document (PRD) functional requirement F10 and acceptance criterion AC8 and the constraint "no configuration knobs" in CLAUDE.md). Recorded 15 November 2026.

## Decision

The Compose checker has no `--config` option and no thresholds. The standard has no numeric thresholds. Every rule, including the ports range 1 to 65535 in ENV-005, is compiled in. The checker's rule code takes the parsed file and nothing else (no `config` argument).

## Why

Configuration can only tune a number (PRD F10, section 12). The Compose standard has none to tune, and an empty option is a place for a future escape hatch. The design (solution design, section 9, item 4) left the choice open; this closes it.

## Consequences

- `composecheck/rules/*.py` and `composecheck/rules/base.py` stop importing `Thresholds` and take `check(source)`. The current scaffold passes `config` and imports `..config`, which does not exist. We change it when the rules are built, not in this step.
- If a rule ever needs a number that differs between projects, that is a new standard version and a checker release (PRD section 12), not an option.
