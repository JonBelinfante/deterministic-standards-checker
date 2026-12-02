# python-kind: library
"""Clauses of v2_05_options_naming_structure_platform_tiers, part 3."""

__all__ = ["CLAUSES"]

NAM_005 = "NAM-005"
UNU_001 = "UNU-001"
EVERY_VARIABLE_IS_READ = "every-variable-is-read"
NEVER_READ = "never-read"
UNU_002 = "UNU-002"
CALLED_OR_TRAPPED = "called-or-trapped"
NEVER_CALLED = "never-called"
LIBRARY_IS_EXEMPT = "library-is-exempt"
UNU_003 = "UNU-003"
TERMINATOR_LAST = "terminator-last"
AFTER_RETURN = "after-return"
STX_001 = "STX-001"
IN_ORDER = "in-order"
CONSTANT_BEFORE_IMPORT = "constant-before-import"
STX_002 = "STX-002"
ONLY_TEMPLATE_STATEMENTS = "only-template-statements"
FREE_STANDING_COMMAND = "free-standing-command"
STX_003 = "STX-003"
MAIN_LAST = "main-last"
STX_004 = "STX-004"
SMALL_SET = "small-set"
MISSING_DIE_AND_USAGE = "missing-die-and-usage"

CLAUSES = [
    # NAM-005: file names.
    (
        NAM_005, 0,
        "An executable named in lower-case words joined by hyphens, ending "
        "`.sh`, is accepted.",
        "executable-name",
        "Bad_Name",
    ),
    (
        NAM_005, 0,
        "An executable with capitals or underscores in its name is reported.",
        "executable-name",
        "Bad_Name",
    ),
    (
        NAM_005, 0,
        "A library is named like an executable: lower-case words joined by "
        "hyphens, ending `.sh`.",
        "string-utils",
        "Bad_Library_Name",
    ),
    (
        NAM_005, 0,
        "A name ending `.lib.sh` is reported: the kind comes from the "
        "header, not the name.",
        "string-utils",
        "string-utils.lib",
    ),
    # UNU-001: every variable that is set is read.
    (
        UNU_001, 0,
        "Variables that are all read are accepted.",
        EVERY_VARIABLE_IS_READ,
        NEVER_READ,
    ),
    (
        UNU_001, 0,
        "A variable that is set and never read is reported.",
        EVERY_VARIABLE_IS_READ,
        NEVER_READ,
    ),
    (
        UNU_001, 0,
        "A variable assigned twice and never read is reported once.",
        EVERY_VARIABLE_IS_READ,
        "assigned-twice-never-read",
    ),
    (
        UNU_001, 0,
        "A loop variable that is never read is reported.",
        EVERY_VARIABLE_IS_READ,
        "loop-target-not-read",
    ),
    (
        UNU_001, 0,
        "Appending to an array does not read it.",
        EVERY_VARIABLE_IS_READ,
        "array-append-does-not-read",
    ),
    (
        UNU_001, 0,
        "A value discarded into `_` and an exported variable are exempt.",
        "discard-and-export",
        NEVER_READ,
    ),
    (
        UNU_001, 0,
        "Reads in arithmetic and in a subscript count.",
        "read-in-arithmetic-and-in-a-subscript",
        NEVER_READ,
    ),
    (
        UNU_001, 0,
        "A read inside a here-document body counts.",
        "read-inside-a-here-document",
        NEVER_READ,
    ),
    (
        UNU_001, 0,
        "A read in `[[ -v name ]]` counts.",
        "read-only-in-a-test",
        NEVER_READ,
    ),
    (
        UNU_001, 0,
        "A prefix assignment is for the child command.",
        "prefix-assignments-are-for-the-child",
        NEVER_READ,
    ),
    (
        UNU_001, 0,
        "A script with no variables has nothing to check.",
        "no-variables",
        NEVER_READ,
    ),
    (
        UNU_001, 0,
        "`IFS`, assigned and never read, is exempt.",
        "ifs-is-exempt",
        NEVER_READ,
    ),
    (
        UNU_001, 0,
        "`CLEANUP_PATHS` and the other state `runtime.sh` declares are not "
        "reported as set and never read in a script that imports it.",
        "state-supplied-by-runtime",
        NEVER_READ,
    ),
    # UNU-002: every function is called.
    (
        UNU_002, 0,
        "A function that is called, or named by a `trap`, is accepted.",
        CALLED_OR_TRAPPED,
        NEVER_CALLED,
    ),
    (
        UNU_002, 0,
        "A function that is never called is reported.",
        CALLED_OR_TRAPPED,
        NEVER_CALLED,
    ),
    (
        UNU_002, 0,
        "A function that only calls itself is reported.",
        CALLED_OR_TRAPPED,
        "only-calls-itself",
    ),
    (
        UNU_002, 0,
        "A call from another function counts.",
        "called-from-another-function",
        NEVER_CALLED,
    ),
    (
        UNU_002, 0,
        "A handler named inside a trap string counts.",
        "named-in-a-trap-string",
        NEVER_CALLED,
    ),
    (
        UNU_002, 0,
        "A library's functions are its interface and are exempt.",
        LIBRARY_IS_EXEMPT,
        NEVER_CALLED,
    ),
    (
        UNU_002, 0,
        "A script with no functions has nothing to check.",
        "no-functions",
        NEVER_CALLED,
    ),
    (
        UNU_002, 0,
        "A function named in a `trap` action that expands a variable (`trap "
        "\"fn ${name}\" INT`) is called, not unused.",
        "named-in-a-trap-string-that-expands-a-variable",
        NEVER_CALLED,
    ),
    # UNU-003: no command after an unconditional return, exit, break or
    # continue.
    (
        UNU_003, 0,
        "A terminator as the last command of a block is accepted.",
        TERMINATOR_LAST,
        AFTER_RETURN,
    ),
    (
        UNU_003, 0,
        "A command after `return` is reported.",
        TERMINATOR_LAST,
        AFTER_RETURN,
    ),
    (
        UNU_003, 0,
        "A command after `break` is reported.",
        TERMINATOR_LAST,
        "after-break",
    ),
    (
        UNU_003, 0,
        "A command after `exit` in a branch is reported.",
        TERMINATOR_LAST,
        "after-exit-in-a-branch",
    ),
    (
        UNU_003, 0,
        "A command after `return` in a `case` branch is reported.",
        TERMINATOR_LAST,
        "case-branch-after-terminator",
    ),
    (
        UNU_003, 0,
        "`cmd && return 1` is conditional, so what follows can run.",
        "conditional-return",
        AFTER_RETURN,
    ),
    (
        UNU_003, 0,
        "A terminator joined by `&&` is not unconditional.",
        "terminator-with-a-condition-is-not-unconditional",
        AFTER_RETURN,
    ),
    (
        UNU_003, 0,
        "A script with no terminator has nothing to check.",
        "nothing-to-check",
        AFTER_RETURN,
    ),
    (
        UNU_003, 0,
        "A command after `continue`, and after `return` in a function, is "
        "reported.",
        TERMINATOR_LAST,
        "after-continue-and-return",
    ),
    # STX-001: top-level order.
    (
        STX_001, 0,
        "Statements in the standard's order are accepted.",
        IN_ORDER,
        CONSTANT_BEFORE_IMPORT,
    ),
    (
        STX_001, 0,
        "A constant before the environment block is reported.",
        IN_ORDER,
        CONSTANT_BEFORE_IMPORT,
    ),
    (
        STX_001, 0,
        "A function before the constants is reported.",
        IN_ORDER,
        "function-before-constant",
    ),
    (
        STX_001, 0,
        "The entry point before the traps is reported.",
        IN_ORDER,
        "main-before-traps",
    ),
    (
        STX_001, 0,
        "A locale pin in a script with no sort-sensitive command is reported.",
        IN_ORDER,
        "pin-without-a-sort-command",
    ),
    (
        STX_001, 0,
        "Library imports come after the other constants and before the state "
        "declarations.",
        "library-imports-in-order",
        "constant-after-a-library-import",
    ),
    (
        STX_001, 0,
        "Comments do not affect the order.",
        "comments-do-not-matter",
        CONSTANT_BEFORE_IMPORT,
    ),
    (
        STX_001, 0,
        "Statements that fit nowhere in the order are left to STX-002.",
        "statements-that-fit-nowhere-are-left-to-stx-002",
        CONSTANT_BEFORE_IMPORT,
    ),
    (
        STX_001, 0,
        "A library is not checked.",
        LIBRARY_IS_EXEMPT,
        CONSTANT_BEFORE_IMPORT,
    ),
    (
        STX_001, 0,
        "The call `trap_signals` belongs to the traps, after the functions "
        "and before `main \"$@\"`.",
        "the-trap-signals-call-is-in-the-traps-group",
        "constant-after-a-library-import",
    ),
    # STX-002: the only top-level commands.
    (
        STX_002, 0,
        "Only the template statements at the top level are accepted.",
        ONLY_TEMPLATE_STATEMENTS,
        FREE_STANDING_COMMAND,
    ),
    (
        STX_002, 0,
        "A library import is allowed at the top level.",
        "library-import-is-allowed",
        FREE_STANDING_COMMAND,
    ),
    (
        STX_002, 0,
        "A free-standing command is reported.",
        ONLY_TEMPLATE_STATEMENTS,
        FREE_STANDING_COMMAND,
    ),
    (
        STX_002, 0,
        "A plain assignment is reported.",
        ONLY_TEMPLATE_STATEMENTS,
        "assignment",
    ),
    (
        STX_002, 0,
        "A loop at the top level is reported.",
        ONLY_TEMPLATE_STATEMENTS,
        "loop",
    ),
    (
        STX_002, 0,
        "`export` of anything other than the locale pin is reported.",
        ONLY_TEMPLATE_STATEMENTS,
        "export-other-than-the-pin",
    ),
    (
        STX_002, 0,
        "Which `shopt` forms are allowed is OPT-002's decision.",
        "other-shopt-forms-are-left-to-opt-002",
        FREE_STANDING_COMMAND,
    ),
    (
        STX_002, 0,
        "A library is not checked.",
        LIBRARY_IS_EXEMPT,
        FREE_STANDING_COMMAND,
    ),
    (
        STX_002, 0,
        "The call `trap_signals` is allowed at the top level, among the "
        "traps (decision 024).",
        "the-trap-signals-call-is-allowed",
        "assignment",
    ),
    # STX-003: `main` is defined and is the last command.
    (
        STX_003, 0,
        "A `main` function and `main \"$@\"` as the last command are "
        "accepted.",
        MAIN_LAST,
        "no-main",
    ),
    (
        STX_003, 0,
        "A script with no `main` is reported.",
        MAIN_LAST,
        "no-main",
    ),
    (
        STX_003, 0,
        "Something after `main \"$@\"` is reported.",
        MAIN_LAST,
        "something-after",
    ),
    (
        STX_003, 0,
        "`main` called without `\"$@\"` is reported.",
        MAIN_LAST,
        "arguments-dropped",
    ),
    (
        STX_003, 0,
        "A comment after `main \"$@\"` is not a command.",
        "comment-after-main-is-not-a-command",
        "something-after",
    ),
    # STX-004: each tier defines its functions.
    (
        STX_004, 0,
        "A small script that defines `log`, `die`, `usage` and `main` is "
        "accepted.",
        SMALL_SET,
        MISSING_DIE_AND_USAGE,
    ),
    (
        STX_004, 0,
        "Each missing function is reported.",
        SMALL_SET,
        MISSING_DIE_AND_USAGE,
    ),
    (
        STX_004, 0,
        "A medium script also needs `on_error`, `start_run_log`, "
        "`end_run_log`, `cleanup`, `on_signal` and `trap_signals`.",
        SMALL_SET,
        "medium-needs-six-more",
    ),
    (
        STX_004, 0,
        "A library has no tier and is not checked.",
        "library-has-no-tier",
        MISSING_DIE_AND_USAGE,
    ),
    (
        STX_004, 0,
        "A script that imports `runtime.sh` is not asked to define the "
        "functions it supplies (`log`, `die`, `on_error`, `start_run_log`, "
        "`cleanup`, `require_commands`) (decision 023).",
        "runtime-supplies-the-medium-functions",
        "medium-needs-six-more",
    ),
]
