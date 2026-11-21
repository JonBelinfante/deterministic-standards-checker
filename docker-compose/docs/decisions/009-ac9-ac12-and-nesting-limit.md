# 009. AC9 and AC12 apply to Compose; nesting limit 64

Status: **agreed by Jon, 15 November 2026.**

## Decision

- AC9 (the verdict contract) applies: every finding has rule ID, principle, location, reason, fix and result, in text and JSON.
- AC12 (the checker never executes, sources or evaluates input) applies. Nothing is interpolated or run. A safety test uses a file whose commands would write a file if run.
- The nesting limit of the YAML parser is 64, the Bash value (Bash decision 016). A file nested deeper fails STRUCT-001. The Compose checker holds its own copy of the constant (decision 001).
