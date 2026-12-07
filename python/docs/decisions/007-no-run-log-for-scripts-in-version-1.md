# Python decision 007. No run-log rule for scripts in version 1

<!-- toc -->

- [Decision](#decision)
- [Why](#why)
- [Consequences](#consequences)

<!-- tocstop -->

Status: **agreed by Jon, 30 November 2026.**

## Decision

Version 1 of the Python standard has no rule that requires a script to keep a log of each run. Principle P8 (observable) is served by the logging rules LOG-001 to LOG-006 and by the rules on exceptions.

## Why

Bash decision 024 requires a private run log for a medium or large script, through helper functions in a shared `runtime.sh`. Python has no equivalent without one of two costs. A copy of the helper in every script fights the single-file idea, and an imported helper is a file the checker may not follow (no cross-file checks, PRD section 6). A per-run log file also needs a clock, and a size tier would be needed to exempt small scripts. This is new scope, which decision A5 and the scope rule in `CLAUDE.md` say to avoid without a real case.

## Consequences

- P8 is cited by 11 rules, P6 by 5 and P7 by 8. The standard says so in its principles table.
- The question is reopened when a real script shows what the rule should require.
