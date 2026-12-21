# Interactive scripts: design proposal

<!-- toc -->

- [Status](#status)
- [What the checker does today](#what-the-checker-does-today)
- [Proposal](#proposal)
- [Draft rule texts](#draft-rule-texts)
- [What does not change](#what-does-not-change)
- [Considered and rejected](#considered-and-rejected)
- [Constraints check](#constraints-check)
- [Effect on `mac_cleanup.sh`](#effect-on-mac_cleanupsh)
- [Test and delivery plan](#test-and-delivery-plan)
- [Decisions for Jon](#decisions-for-jon)

<!-- tocstop -->

## Status

Proposal for Jon's approval, task T5 of the [remediation plan](interactive-and-crash-remediation-plan.md). No code is written. Jon has chosen a separate header line, not a third value of `script-kind`, to declare an interactive script (10 December 2026). Everything else below is a recommendation.

## What the checker does today

The standard says interactive scripts "are not covered" (section 6), but the checker judges them anyway. I probed each interactive construct on its own, added to the reference script `hello.sh`:

| Construct | Result today |
| --- | --- |
| `read -r -p "Continue? " reply` | Passes (except QUO-004: the prompt must be single-quoted) |
| `read -r reply </dev/tty` | Passes |
| `read -r -t 5 reply`, `[[ -t 0 ]]`, `select` | Pass |
| `printf '\033[1m%s\033[0m\n' "${name}"` (colour) | Passes |
| `red=$'\033[0;31m'` (colour) | Passes |
| `echo -e "\033[1m…"` | BAN-012 |
| `printf 'Continue? ' >&2` (the prompt on the terminal) | **CLI-006**: `>&2` is allowed only inside `log` |
| `printf 'Continue? '` (the prompt on stdout) | Passes, but pollutes the results a caller pipes |
| `tput cols` | REQ-002 until `tput` is listed in `# Requires:` |

So the standard does not forbid interactivity. It says nothing about how to do it well, and one rule (CLI-006) pushes prompts onto standard output. Five faults then go unreported:

1. **No terminal, no answer.** `read` at end of input returns 1. Under `set -e` the script stops with an error trace and no explanation, or, with a pipe for stdin, reads data as if it were answers.
2. **No way to run unattended.** Nothing asks for an "assume yes" option, so a cron job either hangs or fails.
3. **Colour in a log or a pipe.** Escape codes are written whatever stdout is, and `NO_COLOR` is ignored.
4. **Every script invents its own prompt**, so each answer rule (default, case, blank) differs.
5. **Ctrl-C leaves the screen or the temporary files in a mess**, unless the script has the medium template's signal traps. Nothing says an interactive script needs them.

## Proposal

### 1. Declaration: a separate header line

```bash
# script-kind: executable
# Interactive: yes
# Purpose: ...
```

- The only value is `yes`. A script that is not interactive has no line (one spelling, as with `script-kind`). Executables only.
- It goes straight after `script-kind` (HDR-004 order: `script-kind`, `Interactive`, `Purpose`, `Usage`, `Requires`, `Depends`, `Exit codes`).
- The checker never infers that a script is interactive (F7). It does check that the declaration and the code agree, in both directions (INT-001).

### 2. One reserved library, `interactive.sh`

`runtime.sh` is not touched, so every existing script and every copy of `runtime.sh` is unaffected. An interactive script imports a second reserved library beside it, word for word like `runtime.sh` (LIB-004, LIB-005):

```bash
source "${SCRIPT_DIR}runtime.sh"
source "${SCRIPT_DIR}interactive.sh"
```

It holds three stateless functions (no top-level state, so OBS-002 and ERR-007 are not affected):

| Function | What it does |
| --- | --- |
| `confirm ASSUME MESSAGE` | Asks a yes or no question and returns 0 for yes, 1 for no. The default is no (blank or end of input). If `ASSUME` is `1` it returns 0 without asking. If there is no terminal and `ASSUME` is not `1`, it calls `die 2 "no terminal to ask: MESSAGE (use --yes)"`. It reads from `/dev/tty`, never from stdin, so piped input is data and not answers. The prompt goes to the terminal, not to stdout. |
| `ask MESSAGE DEFAULT` | The same for free text: prints the answer, or `DEFAULT` when blank, on standard output. Same no-terminal behaviour (`die 2`). |
| `paint COLOUR TEXT` | Prints `TEXT` in `red`, `green`, `yellow` or `bold`, but only when stdout is a terminal, `NO_COLOR` is unset or empty and `TERM` is not `dumb`. Otherwise it prints the plain text. |

The ASSUME flag is passed explicitly, not kept in a global, which keeps state out of the library.

### 3. A new rule family, INT

Six rules, drafted below. The tier rule (TIR-002) gains one clause: an interactive script is at least medium, so it always has the traps and the run log that make Ctrl-C and cleanup safe.

## Draft rule texts

Each rule needs the usual catalogue fields (reason, fix, principle, tiers). Principles in brackets.

- **INT-001** (P2) A script that prompts, which means a `read -p`, a `select`, a `read` that takes its input from `/dev/tty`, or a call to `confirm` or `ask`, declares `# Interactive: yes`. A script that declares it imports `interactive.sh` and uses it at least once. The line sits straight after `script-kind`, has exactly the value `yes`, and is only in an executable. *Why:* whether a script waits for a person decides how it must behave when nobody is there. *Fix:* add or remove the line.
- **INT-002** (P1, P4) An interactive script asks only through `confirm` or `ask`: no `read -p`, no `select`, and no `/dev/tty` outside `interactive.sh`. A `read` that reads a file or a here-string for data is not a prompt and is not affected. *Why:* one prompt means one answer rule, and one place that handles "no terminal". *Fix:* replace the prompt with `confirm` or `ask`.
- **INT-003** (P1) Every call of `confirm` passes its ASSUME argument as the first argument, and an interactive script has a `--yes` option in `main`'s argument `case` (CLI-003) that sets the value passed. *Why:* an unattended run must be able to say yes in advance, and a script must never hang waiting. *Fix:* add `--yes` and pass it as the first argument.
- **INT-004** (P4) Colour is written only through `paint`. An escape sequence (`\033`, `\e`, `\x1b`, `$'\033`) or a `tput` colour or style (`setaf`, `setab`, `bold`, `sgr0`) appears only in `interactive.sh`. *Why:* colour then follows the terminal and `NO_COLOR` the same way everywhere, and never reaches a log or a pipe. *Fix:* use `paint red "text"`.
- **INT-005** (P8) A script that does not declare `# Interactive: yes` has none of the above: no `confirm`, `ask`, `paint`, `read -p`, `select` or `/dev/tty`. *Why:* the mirror of INT-001, so a prompt cannot hide in a script that claims to be unattended. *Fix:* declare it, or remove the prompt.
- **LIB-006 and LIB-007** (P6) The same as LIB-004 and LIB-005 for the file `interactive.sh`: word for word, imported only as `source "${SCRIPT_DIR}interactive.sh"` straight after `runtime.sh`, and a script that imports it defines none of its functions.
- **CLI-006** (amended) `>&2` and `/dev/tty` are also allowed inside `confirm`, `ask` and `paint`.
- **TIR-002** (amended) A script that declares `# Interactive: yes` is at least medium.

INT-001 and INT-005 together are the two directions of one check. I would write them as one rule if Jon prefers fewer rules (it would make the family five rules).

## What does not change

- `echo` stays banned (BAN-012). `read` keeps `-r` (BAN-008). `[ ]` stays banned (BAN-003). Nothing in the standard is switched off for an interactive script: there is no "interactive dialect" (PRD F10, section 12).
- `[[ -t 0 ]]` and `[[ -t 1 ]]` stay legal anywhere.
- A script does not have to ask before a destructive step. See below.

## Considered and rejected

| Idea | Why not |
| --- | --- |
| Relax the rules for interactive scripts | It is a per-project dialect and an escape hatch (PRD section 6 and 12). |
| Infer interactivity and apply the rules silently | The checker never guesses (F7, constraint 9). |
| Put the functions in `runtime.sh` | It would change `runtime.sh`, so every existing copy would fail LIB-004 until refreshed, for scripts that never prompt. |
| Require `confirm` before every destructive command (`rm -r`, `docker prune`) | It cannot be judged deterministically: whether a command is destructive depends on its arguments and on what they point at. A later rule could list a fixed set of commands. |
| Mandate `--dry-run` | It is a design choice of the script, not a property of the standard, and the checker cannot tell whether it works. |
| A global `ASSUME_YES` | Hidden state. An explicit argument is one word longer and cannot be forgotten. |

## Constraints check

- **Deterministic and static:** every rule reads the syntax tree. `confirm` and `paint` decide at run time, but the checker never runs a script.
- **Pass or fail only, no waivers, rules in the binary:** met. The new rules are in the catalogue like any other.
- **No cross-file checks:** `interactive.sh` is compared with a reference text built into the checker, as `runtime.sh` is, and an import is never followed (F9).
- **Single-file deliverable and independence of flavours:** the work is in `bash/` only.

## Effect on `mac_cleanup.sh`

It would need to: declare `# Interactive: yes`, import `interactive.sh`, replace `ask` and `confirm` with the library's, send colour through `paint`, add `--yes`, and the dry-run switch stays as the script's own option. It would also need the medium template, which it needs anyway because of its temporary file and its traps.

## Test and delivery plan

- About 5 rules and 2 amended rules, one clause for each part of each text, each with a passing and a failing golden sample (about 30 clauses).
- `interactive.sh` added to `testdata/comfort/` with a new interactive reference script (Jon asks for it, per `CLAUDE.md`), and `tools/use_runtime.py` taught to bring the new import up to date.
- Standard version 9, from 170 rules to about 175. A decision note for the family and one for the library.
- Existing scripts are unaffected unless they contain a `read -p`, `select`, `/dev/tty` or an escape sequence, in which case INT-005 reports them until they declare the line. I would measure that on the repository's own scripts before the build, and report the number.
- The run timings table is refreshed after the build.

## Decisions for Jon

1. **A second library, `interactive.sh`, not additions to `runtime.sh`.** Recommended: it leaves every existing script untouched.
2. **An explicit ASSUME argument and a `--yes` option (INT-003),** rather than an environment variable. Recommended: no hidden state.
3. **Prompts read from `/dev/tty` and write to the terminal,** so piped input is never taken as an answer, and `confirm` stops with status 2 when there is no terminal and no `--yes`. Recommended.
4. **Whether INT-001 and INT-005 are one rule or two.** Recommended: two, so each finding says which way the mismatch goes.
5. **Whether an interactive script is always at least medium** (the TIR-002 amendment). Recommended: yes, because Ctrl-C handling and cleanup matter most where a person is at the keyboard.

## As built (10 December 2026, decision 030)

- Five rules: INT-001 is the declaration (header, import and use), INT-005 its mirror, INT-002 the prompts, INT-003 `confirm` and `--yes`, INT-004 colour. LIB-006 and LIB-007 hold the library. Seven new rules, 177 in all.
- The library has a fourth function, `require_terminal`, used by `ask` and `confirm`. No CLI-006 change was needed: the prompt goes to `/dev/tty`, not standard error.
- The reference files are `testdata/comfort/interactive.sh` and `clear-cache.sh`. INT-005 reports nothing on the 392 scripts of this repository outside the test data.
- Unit cases for the two branches the goldens miss are in `tests/rules/test_interactive.py`. Coverage is 100 per cent.
