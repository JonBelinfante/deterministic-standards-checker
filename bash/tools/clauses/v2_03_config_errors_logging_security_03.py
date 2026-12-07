# python-kind: library
"""Clauses for CFG, ERR, OBS and SEC, part 3."""

__all__ = ["CLAUSES"]

ERR_006 = "ERR-006"
OR_TRUE = "or-true"
ERR_007 = "ERR-007"
DECLARED = "declared"
OBS_001 = "OBS-001"
FIRST_IN_MAIN = "first-in-main"
LATE = "late"
OBS_002 = "OBS-002"
DECLARED_AND_SET_IN_START = "declared-and-set-in-start"
OBS_003 = "OBS-003"
LITERAL_LEVELS = "literal-levels"
VARIABLE_LEVEL = "variable-level"
OBS_004 = "OBS-004"
CANONICAL_TRAP = "canonical-trap"
NO_TRAP = "no-trap"
OBS_005 = "OBS-005"
LOGS_FIRST = "logs-first"
LOGS_NOTHING = "logs-nothing"
OBS_007 = "OBS-007"
SAFE_MESSAGE = "safe-message"

CLAUSES = [
    (
        ERR_006, 0,
        "Only `||` is covered: `&& true` is accepted.",
        "and-true",
        OR_TRUE,
    ),
    (
        ERR_006, 0,
        "An `&&` list is accepted.",
        "and-list-is-fine",
        OR_TRUE,
    ),
    (
        ERR_006, 0,
        "A fallback that is a real command, such as `|| die 1 failed`, is "
        "accepted.",
        "other-fallback-is-fine",
        OR_TRUE,
    ),
    # ERR-007: CLEANUP_PATHS is declared at the top level.
    (
        ERR_007, 0,
        "`declare -a CLEANUP_PATHS=()` at the top level is accepted; a "
        "script that never declares it is reported at line 1.",
        DECLARED,
        "missing",
    ),
    (
        ERR_007, 0,
        "Any other form, such as `CLEANUP_PATHS=()`, is reported.",
        DECLARED,
        "other-form",
    ),
    (
        ERR_007, 0,
        "`readonly -a CLEANUP_PATHS=()` is reported, since the array is "
        "appended to.",
        DECLARED,
        "readonly",
    ),
    (
        ERR_007, 0,
        "A declaration with the wrong form is reported where it is written.",
        DECLARED,
        "wrong-form",
    ),
    (
        ERR_007, 0,
        "A declaration inside a function is not a top-level declaration.",
        DECLARED,
        "declared-inside-a-function-is-not-at-the-top",
    ),
    (
        ERR_007, 0,
        "A library is not checked.",
        "library-not-applicable",
        "missing",
    ),
    (
        ERR_007, 0,
        "A script that imports `runtime.sh` does not declare "
        "`CLEANUP_PATHS`; if it does it is reported (decision 023).",
        "imported-and-not-declared",
        "declared-in-a-script-that-imports",
    ),
    # OBS-001: `main` calls `start_run_log` straight after
    # `require_commands`.
    (
        OBS_001, 0,
        "`start_run_log \"$@\"` as the first statement after the `local` "
        "lines is accepted.",
        FIRST_IN_MAIN,
        LATE,
    ),
    (
        OBS_001, 0,
        "`start_run_log \"$@\"` before `require_commands` is accepted: the "
        "arguments and the tools are checked after the log exists (decision "
        "023).",
        "before-require-commands",
        "after-require-commands",
    ),
    (
        OBS_001, 0,
        "`start_run_log` straight after `require_commands` is reported: "
        "`require_commands` no longer comes first.",
        FIRST_IN_MAIN,
        "after-require-commands",
    ),
    (
        OBS_001, 0,
        "A call that comes later than the first statement is reported.",
        FIRST_IN_MAIN,
        LATE,
    ),
    (
        OBS_001, 0,
        "A `main` that never calls it is reported.",
        FIRST_IN_MAIN,
        "never-called",
    ),
    (
        OBS_001, 0,
        "A call with arguments other than `\"$@\"` is reported.",
        FIRST_IN_MAIN,
        "called-with-arguments",
    ),
    (
        OBS_001, 0,
        "A call without `\"$@\"` is reported: the log records the names of "
        "the options (decision 024).",
        FIRST_IN_MAIN,
        "called-without-the-arguments",
    ),
    (
        OBS_001, 0,
        "A `start_run_log` that is not the canonical function is reported.",
        FIRST_IN_MAIN,
        "changed-function",
    ),
    (
        OBS_001, 0,
        "A file with neither `main` nor `start_run_log` has nothing to check.",
        "no-main-and-no-function",
        LATE,
    ),
    # OBS-002: RUN_LOG is declared at the top and assigned only in
    # `start_run_log`.
    (
        OBS_002, 0,
        "`declare RUN_LOG=''` at the top, assigned only in `start_run_log`, "
        "is accepted.",
        DECLARED_AND_SET_IN_START,
        "not-declared",
    ),
    (
        OBS_002, 0,
        "A script that does not declare it is reported.",
        DECLARED_AND_SET_IN_START,
        "not-declared",
    ),
    (
        OBS_002, 0,
        "An assignment outside `start_run_log` is reported.",
        DECLARED_AND_SET_IN_START,
        "assigned-elsewhere",
    ),
    (
        OBS_002, 0,
        "An assignment through a declaration command elsewhere is reported.",
        DECLARED_AND_SET_IN_START,
        "assigned-by-a-declaration-elsewhere",
    ),
    (
        OBS_002, 0,
        "A declaration that is not `declare RUN_LOG=''`, such as `readonly`, "
        "is reported.",
        DECLARED_AND_SET_IN_START,
        "readonly-form",
    ),
    (
        OBS_002, 0,
        "A different variable with a similar name is not RUN_LOG.",
        "other-name-is-fine",
        "assigned-elsewhere",
    ),
    (
        OBS_002, 0,
        "`read RUN_LOG` outside `start_run_log` is reported.",
        DECLARED_AND_SET_IN_START,
        "read-into-run-log",
    ),
    (
        OBS_002, 0,
        "`printf -v RUN_LOG` outside `start_run_log` is reported.",
        DECLARED_AND_SET_IN_START,
        "printf-v-into-run-log",
    ),
    (
        OBS_002, 0,
        "`mapfile RUN_LOG` outside `start_run_log` is reported.",
        DECLARED_AND_SET_IN_START,
        "mapfile-into-run-log",
    ),
    (
        OBS_002, 0,
        "`RUN_LOG` as a `for` loop variable outside `start_run_log` is "
        "reported.",
        DECLARED_AND_SET_IN_START,
        "run-log-as-a-loop-variable",
    ),
    (
        OBS_002, 0,
        "A script that imports `runtime.sh` does not declare `RUN_LOG`; if "
        "it does it is reported (decision 023).",
        "imported-and-not-declared",
        "declared-in-a-script-that-imports",
    ),
    # OBS-003: all logging goes through `log LEVEL MESSAGE`.
    (
        OBS_003, 0,
        "`log INFO`, `log WARN` and `log ERROR` with one message word are "
        "accepted.",
        LITERAL_LEVELS,
        VARIABLE_LEVEL,
    ),
    (
        OBS_003, 0,
        "A level held in a variable is reported.",
        LITERAL_LEVELS,
        VARIABLE_LEVEL,
    ),
    (
        OBS_003, 0,
        "A level other than INFO, WARN and ERROR is reported.",
        LITERAL_LEVELS,
        "unknown-level",
    ),
    (
        OBS_003, 0,
        "More than one message word is reported.",
        LITERAL_LEVELS,
        "message-word-count",
    ),
    (
        OBS_003, 0,
        "A quoted level is accepted.",
        "quoted-level",
        VARIABLE_LEVEL,
    ),
    (
        OBS_003, 0,
        "`logger` is reported.",
        LITERAL_LEVELS,
        "logger",
    ),
    (
        OBS_003, 0,
        "A write to `RUN_LOG` outside `log` is reported.",
        LITERAL_LEVELS,
        "direct-write",
    ),
    (
        OBS_003, 0,
        "The write inside `log` itself is accepted.",
        "redirect-inside-log-is-allowed",
        "direct-write",
    ),
    (
        OBS_003, 0,
        "The definition of `log` is not a call.",
        "function-definition-is-not-a-call",
        VARIABLE_LEVEL,
    ),
    (
        OBS_003, 0,
        "A level in lower case is reported.",
        LITERAL_LEVELS,
        "lowercase-level",
    ),
    (
        OBS_003, 0,
        "A call with no message is reported.",
        LITERAL_LEVELS,
        "no-message",
    ),
    (
        OBS_003, 0,
        "`printf` redirected to `RUN_LOG` outside `log` is reported.",
        LITERAL_LEVELS,
        "printf-to-run-log",
    ),
    # OBS-004: the first trap is the canonical ERR trap.
    (
        OBS_004, 0,
        "The canonical ERR trap with the canonical `on_error` is accepted.",
        CANONICAL_TRAP,
        NO_TRAP,
    ),
    (
        OBS_004, 0,
        "A script with no trap is reported.",
        CANONICAL_TRAP,
        NO_TRAP,
    ),
    (
        OBS_004, 0,
        "A first trap that is something else is reported.",
        CANONICAL_TRAP,
        "other-first-trap",
    ),
    (
        OBS_004, 0,
        "The right handler on the wrong signal is reported.",
        CANONICAL_TRAP,
        "wrong-signal",
    ),
    (
        OBS_004, 0,
        "An `on_error` that is not the canonical text is reported.",
        CANONICAL_TRAP,
        "changed-on-error",
    ),
    (
        OBS_004, 0,
        "Indentation and a trailing comment do not matter.",
        "indent-and-comments-do-not-matter",
        "wrong-signal",
    ),
    (
        OBS_004, 0,
        "Only the first trap is judged here; later traps are left to SUB-004.",
        "second-trap-is-not-this-rules-business",
        "other-first-trap",
    ),
    (
        OBS_004, 0,
        "The canonical trap line is accepted even when the file has no "
        "`on_error` function (a missing function is left to STX-004).",
        "canonical",
        NO_TRAP,
    ),
    (
        OBS_004, 0,
        "The `trap` command inside `trap_signals` is not the first trap of "
        "the script.",
        "the-trap-inside-trap-signals-is-not-the-first",
        "changed-on-error",
    ),
    # OBS-005: `cleanup` first logs the final status.
    (
        OBS_005, 0,
        "`cleanup` whose first statement after the `local` lines is "
        "`end_run_log \"${status}\"` is accepted.",
        LOGS_FIRST,
        LOGS_NOTHING,
    ),
    (
        OBS_005, 0,
        "A `cleanup` that does something else first is reported.",
        LOGS_FIRST,
        LOGS_NOTHING,
    ),
    (
        OBS_005, 0,
        "A `cleanup` that writes `finished with status` itself with `log`, "
        "and not through `end_run_log`, is reported (decision 024).",
        LOGS_FIRST,
        "logs-directly",
    ),
    (
        OBS_005, 0,
        "`end_run_log` must be called with `\"${status}\"` and nothing else.",
        LOGS_FIRST,
        "wrong-arguments",
    ),
    (
        OBS_005, 0,
        "The `local` lines may come first.",
        "after-locals",
        LOGS_NOTHING,
    ),
    (
        OBS_005, 0,
        "A script with neither `cleanup` nor `end_run_log` is left to "
        "STX-004.",
        "no-cleanup",
        LOGS_NOTHING,
    ),
    (
        OBS_005, 0,
        "A function named `end_run_log` that is not the canonical text is "
        "reported.",
        LOGS_FIRST,
        "changed-end-run-log",
    ),
    # OBS-007: log messages never expand a secret-like variable.
    (
        OBS_007, 0,
        "A message that expands a secret-like variable is reported.",
        SAFE_MESSAGE,
        "secret-in-log",
    ),
    (
        OBS_007, 0,
        "A `die` message that expands one is reported too, since `die` logs "
        "it.",
        SAFE_MESSAGE,
        "secret-in-die",
    ),
    (
        OBS_007, 0,
        "Names are matched in any letter case.",
        SAFE_MESSAGE,
        "secret-names-in-any-case",
    ),
    (
        OBS_007, 0,
        "A name that merely contains the word, such as `tokenizer`, is "
        "reported.",
        SAFE_MESSAGE,
        "names-that-merely-contain-the-word",
    ),
]
