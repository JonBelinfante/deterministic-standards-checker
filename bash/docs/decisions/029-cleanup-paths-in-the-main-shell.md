# 029: CLEANUP_PATHS is changed in the main shell, and only added to

<!-- toc -->

- [Context](#context)
- [Decision](#decision)
- [Consequences](#consequences)

<!-- tocstop -->

Date: 10 December 2026. Approved by Jon Belinfante on 10 December 2026 (clauses 2 to 4 below; clause 1 is a defect fix). It changes the text of ERR-004 and SEC-001 (Bash decision 010).

## Context

The review of `mac_cleanup.sh` (9 December 2026) asked whether the standard stops a temporary file being left behind. It does: ERR-004, ERR-007, SEC-001, TIR-002, OBS-008 and SUB-004 all fired on that script. Probing eleven variants of a script that passes found four gaps.

## Decision

1. **Defect, no text change.** `tmp="$(mktemp)" || die ...`, then the append on the next line, satisfies ERR-004. The checker took the `die` for the next statement and said the path was not added. The `||` or `&&` list that starts with the `mktemp` now counts as the one statement.
2. **ERR-004, new clause.** The addition to `CLEANUP_PATHS` is made in the main shell. An addition inside a subshell, a command substitution, a pipeline stage or a background job is lost when that shell ends: with `f="$(make_tmp)"` the array stays empty and the file is left behind (shown with a short script on 9 December 2026). A function that adds (directly, or by calling one that does) is called as a plain statement, never in one of those places.
3. **SEC-001, new clause.** No `mktemp -u` or `--dry-run`. It makes no file, so there is nothing to clean up, and the name can be taken first.
4. **ERR-004, widened clause.** `CLEANUP_PATHS` is only added to with `+=`. An `unset` of it, or an assignment to it other than the declaration `declare -a CLEANUP_PATHS=()`, drops paths that the trap would remove.

## Consequences

- Seven new clauses (1,315 in all), each with a passing and a failing sample. The sample `assignment-instead-of-append` now has two findings (the `mktemp` and the assignment), so its recorded result changes.
- A script that prints the path of a temporary file from a function and captures it with `$( )` now fails. The fix is to call the function as a statement and have it set a variable.
- The judgement is in `bashcheck/rules/err_shared.py`. A call to a function is matched by name within the one file (there are no cross-file checks, PRD section 6).
