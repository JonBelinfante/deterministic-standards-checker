# 004. Baseline decisions for the Bash standard

<!-- toc -->

- [Decisions](#decisions)
- [Reasons given or recorded](#reasons-given-or-recorded)
- [Notes](#notes)
- [Still open](#still-open)

<!-- tocstop -->

Status: decided by Jon Belinfante, 6 November 2026. These are standards decisions. They are also listed in `docs/bash-standard.md`, section 5.

## Decisions

| Decision | Detail |
| --- | --- |
| Baseline Bash 4.4 | The standard targets Bash 4.4. VER-001 (no later features) and VER-002 (version guard) enforce this. macOS users install a newer Bash. |
| Portable subset | PLT-001 bans commands and flags that differ between GNU, Berkeley Software Distribution (BSD) and BusyBox. GNU userland is not assumed. The supported macOS is 27 or later, the version tested, so `sha256sum`, `md5sum` and `realpath` are allowed. |
| `xargs` banned | PIP-004. Use `find -exec ... {} +` or a `while IFS= read -r` loop. PIP-003 (allow with `-0`) is withdrawn and its identifier (ID) is not reused. |
| 21 candidate rules approved | All became ordinary rules. The comfort corpus must prove those that risk failing legitimate code: ERR-006, CFG-003, CFG-004, CFG-006, FLO-010, PLT-004, PLT-005, SEC-005. |
| Runs alongside ShellCheck | Independent verdicts. HDR-005 bans suppression comments for any tool. |
| No process substitution | PIP-006 stands. The capture-then-`mapfile` pattern does not support file names containing newlines. |
| Configuration route | Environment variables first, a sourced file second (CFG-008). The file only supplies defaults. ShellCheck is run with `-e SC1090`. |
| Two mutable top-level variables | `RUN_LOG` (OBS-002) and `CLEANUP_PATHS` (ERR-007). Traps take no arguments, so they need known state. |
| Why and How to fix wording | Agreed for all rules. |
| Boilerplate in proportion | Small (up to 20 lines of own code), medium (up to 99) and large (100 or more). Size is the script's own code outside the template. The small tier keeps one appended log file per script. The checker infers the tier from the script's content. Nothing is declared. This replaces the earlier decision to keep one full set for every script. |

## Reasons given or recorded

- `xargs`: GNU runs the command once on empty input unless `-r` is given. BSD never does so. Older macOS releases may not accept `-r`. `find -exec ... {} +` behaves the same on Linux, macOS, Git Bash and Alpine. The cost is `xargs -P` and commands whose file list is not the last argument.
- Boilerplate: The corpus shows the cost. `hello.sh` is 146 lines, 7 of them its own work. Revisit with real numbers if it proves too heavy.

## Notes

- Inferring the tier does not conflict with F7 of the Product Requirements Document (PRD). F7 requires a file to declare its *kind* (executable or library). The tier is not a kind. It is a deterministic function of the content, so the same file always gets the same tier.
- Inference means the checker must recognise the template parts exactly, to count a script's own code.

## Still open

The kind declaration form and the final principle set.
