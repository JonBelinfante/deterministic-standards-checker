# 009. AC9 and AC12 apply to Compose; nesting limit 64

Status: **agreed by Jon, 15 November 2026.**

## Decision

- AC9 (the verdict contract) applies: every finding has a rule identifier (ID), principle, location, reason, fix and result, in text and JavaScript Object Notation (JSON).
- AC12 (the checker never executes, sources or evaluates input) applies. The checker interpolates or runs nothing. A safety test uses a file whose commands would write a file if run.
- The nesting limit of the YAML Ain't Markup Language (YAML) parser is 64, the Bash value (Bash decision 016). A file nested deeper fails STRUCT-001. The Compose checker holds its own copy of the constant (decision 001).
