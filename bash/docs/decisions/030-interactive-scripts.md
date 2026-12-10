# 030: Interactive scripts declare themselves and use one library

<!-- toc -->

- [Context](#context)
- [Decision](#decision)
- [Consequences](#consequences)

<!-- tocstop -->

Date: 10 December 2026. Approved by Jon Belinfante on 10 December 2026. It adds rules and amends HDR-004, TIR-002 and LIB-004 (Bash decision 010). Design: `docs/design/interactive-scripts.md`.

## Context

The review of `mac_cleanup.sh` showed that many scripts wait for a person, and the standard said nothing about it. Prompts read from standard input hang in a pipe, colour leaks into logs, and a script run by a scheduler can stop with no message.

## Decision

1. **A header line.** `# Interactive: yes`, second in the header (HDR-004). The checker never guesses it. An interactive script is at least medium (TIR-002).
2. **A second reserved library, `interactive.sh`** (LIB-006, LIB-007), word for word like `runtime.sh`: `require_terminal`, `ask`, `confirm`, `paint` and the constant `TERM`. Prompts use `/dev/tty`, so a pipe is data. With no terminal and no `--yes`, the script stops with status 2.
3. **Five rules (INT-001 to INT-005).** Header and code agree in both directions (INT-001, INT-005); only `ask` and `confirm` prompt (INT-002); `confirm` is given a variable and the script has `--yes` (INT-003); colour only through `paint` (INT-004).
4. **No rule demands a question before a destructive step.** Whether a command is destructive depends on its arguments, which the checker cannot judge.
5. **`runtime.sh` is unchanged**, so scripts that never prompt are unaffected. LIB-004 only gains a sentence about the two libraries.

## Consequences

- Seven new rules (177 in all), 40 new clauses (1,355 in all), a reference script `clear-cache.sh` and the library `interactive.sh` in the comfort corpus.
- A script that prompts without the header now fails INT-005. Existing scripts without prompts are unaffected.
