# 021: An executable may import a library by one fixed `source` line

<!-- toc -->

- [Context](#context)
- [Decision (step 1)](#decision-step-1)
- [Trade-offs the owner accepted](#trade-offs-the-owner-accepted)
- [What was deliberately not decided or built](#what-was-deliberately-not-decided-or-built)
- [Consequences](#consequences)
- [Step 2 (built in decision 023): the standard's own blocks in one shared library](#step-2-built-in-decision-023-the-standards-own-blocks-in-one-shared-library)

<!-- tocstop -->

Date: 14 November 2026. Accepted by Jon Belinfante, who said the standard must not make every script carry a copy of the same code ("it leads to code bloat"). He chose to do both: let scripts import project libraries (step 1), then move the standard's own blocks into one shared library (step 2). He then settled the form of the import. A library is named `.sh`, not `.lib.sh`. An import may be relative to the current directory or to a directory held in an environment variable, as well as relative to the script. This is a standards decision (what "compliant" means) made under decision 010. It moves the Bash standard to **version 5**, from 163 to 165 rules and from 1,205 to 1,236 clauses. **Only step 1 is built.** Step 2 is described at the end and needs its own approval.

## Context

Until now no executable could `source` anything except one configuration file. CFG-008 and STX-002 failed every other `source`. The standard already defines a library kind: `script-kind: library`, `name::function` names, and top-level code limited to functions and constants (HDR-002, NAM-001, STX-101 to STX-103). A conforming library could exist, but no conforming executable could use it. The only way to share a function was to paste it into each script. That is why `log`, `die` and the other canonical blocks are copied into every script.

The Product Requirements Document (PRD) requires that the checker never follows a `source` (F9, AC12). The checker judges one file at a time. So the rules can fix only how the import line is written, and what the importing file may assume.

## Decision (step 1)

Two new rules, family LIB, stage 3, profile F (not for embedded shell), every tier.

**LIB-001.** A library is imported only by a top-level line `source "PATH"`: the word `source` (not `.`), one argument, no redirect. PATH takes one of three forms. What follows the form is literal text, its parts joined by `/`. Each part is `.`, `..` or a lower-case folder name (letters, digits, `-`, `_`), and the last part is a file name `name.sh`:

| Relative to | Written |
| --- | --- |
| The current directory | `source './common/text-tools.sh'` (starts `./` or `../`; single quotes, as there is no expansion) |
| The script | `source "${SCRIPT_DIR}../common/text-tools.sh"` (no `/` after `SCRIPT_DIR`) |
| A directory the environment names | `source "${LIB_DIR}/text-tools.sh"` (the name ends `_DIR` and is imported in the environment block) |

**LIB-002.** A script that imports from `SCRIPT_DIR` declares `readonly SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"` once, after `SCRIPT_NAME`. `SCRIPT_DIR` is the folder the script was started from, **with its trailing `/`**. It is empty when the script was started by its bare name. It comes from parameter expansion alone: no `cd`, `dirname`, `pwd` or command substitution (ERR-003). The form was tested from an absolute path, a bare name, a relative path and `./name`. A symbolic link is not resolved.

**A library is named `name.sh`, like any script.** NAM-005 now has one pattern for both kinds. The kind comes only from the header (HDR-002). A name ending `.lib.sh` is reported. STX-103's prefix is the file name without `.sh`. This is the owner's choice, and it removes a signal that I had argued for. At the importing script the checker cannot see the imported file. The `.lib.sh` suffix was the only evidence on the import line that the file was safe to source. An executable-form file, with its traps, `main` and `exit`, is not safe to source. With `.sh` the checker cannot tell, so a script that imports an executable-form file is not caught. Libraries are still checked as files in their own right, by their header.

**Changes to older rules**
- **CFG-008:** A correct library import is LIB-001's. Every other `source` is still reported.
- **STX-001 and STX-002:** The top-level order gains a new element, **library imports**, between the other constants and the state declarations. Library imports are also a permitted top-level command.
- **REQ-002:** A call `stem::function` into an imported library is not an external command. It therefore need not be listed under `# Requires:`. The stem is the library's file name without `.sh`, with hyphens written as underscores. It must belong to a library the script imports. Any other `a::b` is still an external command.
- **BAN-005:** The path given to `source` must be one quoted string. It is **double-quoted when it has an expansion, and single-quoted when it has none**. It used to require double quotes. That contradicted QUO-004 for a literal path such as `'./common.sh'`. The conflict was found when a literal path failed QUO-004 under a double-quoted form. This changes the BAN-005 golden results: a single-quoted path was reported and now passes.

Libraries cannot import libraries: STX-101 limits a library's top level to functions and readonly constants.

## Trade-offs the owner accepted

- **A path relative to the current directory depends on where the script is started.** It works from the project root and fails from another folder, loudly ("No such file or directory"). The other two forms do not have this problem. The standard allows all three forms. Which form to use is the project's choice. The tests show the first one failing from another folder.
- **Self-containment (P6) is traded.** A script that imports is no longer a single copyable file; the library must be deployed beside it or named by the variable.
- **A library's content is invisible to the importing script's rules.** What an imported function does is outside what the checker can see, like an external program (standard, section 6). FUN-004 cannot tell that `files::remove_old` deletes when it is called from `check_files`.
- **No version or checksum pinning of a library.** A script runs whatever file is at the path, as `source` always does.

## What was deliberately not decided or built

- **No `# Libraries:` header line.** The imports are visible in the file and checked as they are written.
- **No check that an environment directory exists or holds the library.** That is run-time.

## Consequences

- `bashcheck/libraries.py` holds the shared facts, and `bashcheck/rules/lib.py` holds the two rules. The architecture test allows exactly the imports they need.
- The change adds 31 new clauses, each with a passing and a failing sample. It also changes or adds clauses for CFG-008, STX-001, STX-002, REQ-002, NAM-005 and BAN-005. Each of these rules has rule tests. `tests/test_library_import.py` builds an executable and a library in separate folders. It shows that both conform, and that the script runs from four different working directories. The current-directory form fails from another folder. The environment form follows its variable, and a missing library stops the script.
- A script with no import is unaffected. Golden results that changed: BAN-005 (a single-quoted path now passes), NAM-005 (a library is named `.sh`; `.lib.sh` is reported).
- The standard version is 5. The verdict header, `rules` and `version` say so.
- Known gap: step 2, built in decision 023.

## Step 2 (built in decision 023): the standard's own blocks in one shared library

**Settled by [decision 023](023-runtime-library.md) (accepted and built 14 November 2026).** The text below is the question as it stood.

The aim is that a script no longer carries `log`, `die`, `on_error`, `cleanup`, `start_run_log`, `require_commands` and `require_integer`. Moving them is not mechanical, because the rules were written for blocks that sit in the same file:
- The library functions use script state: `RUN_LOG`, `CLEANUP_PATHS`, `SCRIPT_NAME`, `RUN_LOG_DIR`, `INTEGER_PATTERN`. Either the library owns that state, for example with `declare` lines (which STX-101 forbids today), or the script keeps it. In the second case, UNU-001 reports state that the script itself never reads.
- CFG-005 would report the library's reads of those names; CLI-006, CLI-007, OBS-001 to OBS-006, ERR-004, TIR-003, STX-004 and CLI-009 all look for the blocks in the script.
- STX-103 wants every library function to carry the library's name as a prefix, and the canonical functions are called `log` and `die`.

It needs decisions that belong to the owner: who owns the state, whether `usage` and the version guard stay in each script, how the library is deployed and updated, and whether a script may still carry the blocks itself. `usage` and the version guard should stay in each script, because the guard must run before anything is sourced and `usage` is the script's own text. The proposal answered yes to the last question, so no existing script breaks.
