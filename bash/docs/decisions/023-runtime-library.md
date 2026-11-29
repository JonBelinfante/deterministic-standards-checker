# 023: The standard's own functions are imported from one reserved library

<!-- toc -->

- [Context](#context)
- [Principle check (nothing in the constitution or the PRD changes)](#principle-check-nothing-in-the-constitution-or-the-prd-changes)
- [Decision, change by change](#decision-change-by-change)
- [What the project must do (the checker cannot)](#what-the-project-must-do-the-checker-cannot)
- [Trade-offs accepted](#trade-offs-accepted)
- [What was built, and where it differs from the proposal](#what-was-built-and-where-it-differs-from-the-proposal)
- [Open points, as settled](#open-points-as-settled)
- [Order of work](#order-of-work)

<!-- tocstop -->

Date: 14 November 2026. **Status: accepted by Jon Belinfante on 14 November 2026 ("accept all the changes") and built the same day** (Bash standard version 6, 168 rules, 1,278 clauses; released as 0.5.0 the same day). The change request (CR) `change-request-bash-standard.md` raised seven changes, CR-1 to CR-7. The change was reviewed against the constitution (version 1), the Product Requirements Document (PRD, v1.5), the design and the test strategy. **Neither the constitution nor the PRD changes.** The owner made these rulings. P6 is read as "no *unseen* code". A library in the repository that is checked is seen code. Small scripts keep their own copies. The clean-up list stays one list. `runtime.sh` is imported only in the `SCRIPT_DIR` form, and soft links are not resolved, as long as the files are visible before the checks. This is a standards decision under decision 010. It makes the Bash standard **version 6** and continues decision 021 (step 2). The design is in [the solution design](../design/bash-checker-solution-design.md), section 3.12. The tests are in [the test strategy](../design/bash-checker-test-strategy.md), section 8.4.

## Context

Version 5 lets a script import a project library. However, `log`, `die`, `on_error`, `require_commands`, `start_run_log` and `cleanup` are still copied, exactly, into every medium and large script. A change to the canonical text means rewriting every script, and the copies use up the file-length limit (LAY-010). Decision 021 left this as step 2 and listed four questions. This decision answers them.

## Principle check (nothing in the constitution or the PRD changes)

- **P6 (local and self-contained).** The P6 text forbids "fetching and executing unseen code" and "hidden dependence on other files". It requires that "nothing is followed or run without being named". A library in the repository is read in review and checked by the same checker. The import line names it, so it is seen code. These conditions make this true. The file is in the project before the checks run. It is imported in one fixed form. It is never fetched or generated at run time.
- **P8 (observable).** The constitution says the smallest scripts append to one file and larger scripts write a new file for each run. One shared `start_run_log` cannot be both, so **small scripts keep their own `log` and `die` and do not use the runtime library.**
- **PRD F9, AC12 and the non-goal "no cross-file checks".** The checker still never reads, follows or evaluates an import. It checks `runtime.sh` as a file of its own and each script's import line. A passing script means "the import is correct", not that `log` does what it should (the same stated limit as decision 021).
- **Constraint 9 and F7 (the caller chooses the binary; a file declares its kind).** `runtime.sh` is declared `script-kind: library` as any library. Only its reserved *name* gives it the exceptions below.

## Decision, change by change

**CR-1. One reserved library, `runtime.sh` (medium and large scripts).**
1. `runtime.sh` defines `log`, `die`, `on_error`, `start_run_log`, `cleanup` and `require_commands` under their plain names, and declares the two pieces of state (`RUN_LOG`, `CLEANUP_PATHS`) and the import of `RUN_LOG_DIR`. It is the only library allowed plain function names, top-level state and an environment import.
2. The checker compares `runtime.sh` with the canonical text held in the checker (byte for byte, as it does today for the blocks in a script).
3. A script imports it only as `source "${SCRIPT_DIR}runtime.sh"`, as the **first** library import. No other form is allowed. The current-directory form and the environment directory are barred, because they can point outside the project. Soft links are not resolved (LIB-002). `runtime.sh` must be beside the path the script is started by. A missing file stops the script at the import line.
4. A script that imports it no longer defines those functions or state. It keeps `SCRIPT_NAME`, `SCRIPT_DIR`, `usage`, `check_environment`, `main` and the two `trap` lines. Importing it makes a script at least medium (as `mktemp` does, TIR-002).
5. Commands that run only inside `runtime.sh` (`date`, `mktemp`, `rm`) need not appear in the script's `# Requires:`. The names `log`, `die` and the rest are not external commands in a script that imports it.
6. `runtime.sh` is part of the reference examples.

**CR-2. A library may call another library's functions.** A call to another library's `stem::function` from a library is not an external command, **provided the library declares the stem** in a new header line `# Depends:` (after `# Requires:`). The checker checks that the line is well formed. It also checks that every foreign stem called is listed, and that every stem listed is used. It cannot check that the file exists (F9). This changes the request, which made the line optional. An undeclared dependence conflicts with P6 ("declared in one place").

**CR-3. `--help` works when the script's own tools are missing (large scripts).** In a large script, `require_commands` runs after the argument loop and `check_environment`, as CFG-007 already does for the environment. `start_run_log` stays first, so every run, including `--help`, leaves a log (OBS-001). `start_run_log` itself checks the two commands it needs (`date`, `mktemp`). OBS-001 and REQ-004 change. Medium scripts do not call `require_commands` and are unaffected.

**CR-4. Temporary directories.** One list, `CLEANUP_PATHS`. `cleanup` removes with `rm -rf --`. ERR-004 is tightened so that the list receives only the results of `mktemp` (a file or, with `-d`, a directory). The checker already accepts `mktemp -d`. The defect is that the current `rm -f --` leaves a directory behind.

**CR-5. BAN-013** reports `-c` only when it is an option of the shell. That means it comes before the first non-option argument. The rule knows which shell options take a value (`-o`, `-O`, `--rcfile`, `--init-file`). `bash ./tool.sh --flag -c "x"` passes; `bash -c "x"`, `sh -c "x"`, `bash -ec "x"` and `bash -o pipefail -c "x"` still fail.

**CR-6. Reference examples:** a library and a script that imports it; `runtime.sh`.

**CR-7. Documentation:** the `# shellcheck source=` hint (HDR-005 already allows it). The single form of `SCRIPT_DIR` and the rule that forbids the alternatives are to be named after checking. A library may assume `log`, `die` and `SCRIPT_NAME`, and the checker cannot verify that.

## What the project must do (the checker cannot)

`runtime.sh` is in the repository. It is passed to the checker in the same run as the scripts that import it. A pre-commit hook or a continuous integration (CI) step lists it. Any link to it is a link to a file that is itself in the repository. The checker neither follows nor resolves links.

## Trade-offs accepted

- A script that imports `runtime.sh` is not a single copyable file.
- The P1 and P8 guarantees now rest on a second file being checked too.
- A missing `runtime.sh` fails with Bash's own message and status 1, before logging exists (listed with the configuration-file gap).
- No version or checksum pinning of the library (as decision 021).

## What was built, and where it differs from the proposal

- **New rules:** LIB-003 (`# Depends:`), LIB-004 (`runtime.sh` word for word) and LIB-005 (the import form and order). HDR-004 puts `Depends` between `Requires` and `Exit codes`.
- **REQ-004 and OBS-001:** `start_run_log` is the first statement of `main`; in a large script `require_commands` follows the argument loop, the check of the positional arguments and `check_environment`. `start_run_log` checks `date` and `mktemp` itself with a loop (a literal `command -v date` is read by ERR-004 and SEC-001 as running the command through the `command` wrapper).
- **ERR-004 and ERR-005:** nothing but a `mktemp` result may be added to `CLEANUP_PATHS` (`mktemp -d` was already accepted), and `cleanup` removes with `rm -rf -- "${CLEANUP_PATHS[@]:?no paths to remove}"`; ERR-005 now accepts the array guard `${list[@]:?message}`.
- **BAN-013:** a script held in a variable counts as the first word that is not an option, so `bash "${tool}" -c x` passes.
- **`runtime.sh` is not a new kind.** It declares `script-kind: library`; only its name carries the exceptions (STX-101, STX-103, CFG-005, FLO-006). Its golden pair is the single file `runtime.sh` in `pass/` and `fail/`. That form is needed because the rule keys on the file name. The other cases are rule tests with an explicit path.
- **A script that imports `runtime.sh` must not declare `RUN_LOG` or `CLEANUP_PATHS`** (OBS-002, ERR-007), and cannot import `RUN_LOG_DIR` again: `runtime.sh` makes it `readonly`.
- **The migration tool** is `tools/use_runtime.py`. It converted the four reference scripts. `hello.sh` (small) and the repository's own scripts (`tools/release.sh`, `tools/plugin-installer.sh`, `tests/portability/run-corpus.sh`) keep their own blocks, and that remains allowed.
- **Golden results that changed** are listed in the CHANGELOG (OBS-001, REQ-004, ERR-004, and the new samples).
- **Checked:** the full suite, `make py-run`, and the 33-check portability corpus with the rewritten scripts on macOS, Bash 5.0.18, Debian 13 and Alpine 3.24 (33 passed on each).

## Open points, as settled

The owner accepted every change. For the five points that the proposal left open, the recommendation in this note is the ruling.

1. **`require_integer`** moves into `runtime.sh` with the other canonical blocks, since its text is identical in every script that uses it.
2. **Import order:** the existing order, with `runtime.sh` as the first line of the library-imports block (`SCRIPT_DIR` must be declared after `SCRIPT_NAME`, before any import).
3. **Importing `runtime.sh` makes a script at least medium** (a new clause in TIR-002), as `mktemp` does. One rule for one behaviour.
4. **The comfort corpus** is rewritten so that four of the five scripts import `runtime.sh`; `hello.sh` (small) is unchanged. The owner asked for this change to whole scripts (CLAUDE.md), and each rewritten script must pass every rule.
5. **A migration tool** for existing scripts (delete the functions and state, add the import, prune `# Requires:`) is built last, as a separate script in `tools/`, outside the checker. It is a convenience, not part of the product, and it makes no judgement.

## Order of work

The order was as follows.

- CR-5 and CR-3
- CR-2
- CR-1 with CR-4 and `require_integer`
- the rewritten reference scripts and CR-6
- CR-7 and the documentation
- the migration tool

Then the full suite, the portability corpus on all four platforms, `make py-docs`, the CHANGELOG and a release as 0.5.0 (a minor version, as in decision 022; `v0.5.0` was cut on 14 November 2026). Each step is done only when its tests pass (`make py-test`).
