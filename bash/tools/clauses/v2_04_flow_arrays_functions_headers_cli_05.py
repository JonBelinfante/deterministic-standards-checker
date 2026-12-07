# python-kind: library
"""Clauses for PIP, FLO, ARR, FUN, HDC, HDR, REQ and CLI, part 5."""

__all__ = ["CLAUSES"]

CLI_001 = "CLI-001"
LOOP_FORM = "loop-form"
NO_HELP_BRANCH = "no-help-branch"
CLI_002 = "CLI-002"
THE_LOOP = "the-loop"
ARITHMETIC_CONDITION_SPELLED_DIFFE = "arithmetic-condition-spelled-differently"
CLI_003 = "CLI-003"
ALL_FOUR_BRANCHES = "all-four-branches"
MISSING_BRANCHES = "missing-branches"
CLI_004 = "CLI-004"
CHECKED_FIRST = "checked-first"
UNCHECKED = "unchecked"
CLI_005 = "CLI-005"
STANDARD_CODES = "standard-codes"
ODD_CODE = "odd-code"
CLI_006 = "CLI-006"
STDERR_IN_LOG = "stderr-in-log"
STDERR_ELSEWHERE = "stderr-elsewhere"
CLI_007 = "CLI-007"
EXIT_IN_DIE = "exit-in-die"
CLI_008 = "CLI-008"
LONG_WITH_SHORT = "long-with-short"
SHORT_ONLY = "short-only"
LONG_ONLY = "long-only"

CLAUSES = [
    (
        CLI_001, 0,
        "`exit 0` instead of `return 0` is reported.",
        LOOP_FORM,
        "exit-zero",
    ),
    (
        CLI_001, 0,
        "Another command between `usage` and `return 0` is reported.",
        LOOP_FORM,
        "extra-command-between-usage-and-return",
    ),
    (
        CLI_001, 0,
        "A `main` with no `-h | --help` branch is reported.",
        LOOP_FORM,
        NO_HELP_BRANCH,
    ),
    (
        CLI_001, 0,
        "In the small form, `usage` alone is accepted.",
        "small-form",
        "small-form-with-return",
    ),
    (
        CLI_001, 0,
        "In the small form, a `return 0` after `usage` is reported.",
        "small-form",
        "small-form-with-return",
    ),
    (
        CLI_001, 0,
        "`--help | -h` in either order counts.",
        "order-of-the-two-patterns-does-not-matter",
        NO_HELP_BRANCH,
    ),
    (
        CLI_001, 0,
        "A script with no `main` is left to STX-003.",
        "no-main",
        NO_HELP_BRANCH,
    ),
    (
        CLI_001, 0,
        "A help branch with only `-h` is reported.",
        LOOP_FORM,
        "help-branch-with-only-the-short-form",
    ),
    (
        CLI_001, 0,
        "A help branch with only `--help` is reported.",
        LOOP_FORM,
        "help-branch-with-only-the-long-form",
    ),
    # CLI-002: arguments are parsed with a `while` loop and a `case`.
    (
        CLI_002, 0,
        "`while (( $# > 0 ))` around `case \"${1}\"` is accepted.",
        THE_LOOP,
        "for-loop",
    ),
    (
        CLI_002, 0,
        "A `for` loop over the arguments is reported.",
        THE_LOOP,
        "for-loop",
    ),
    (
        CLI_002, 0,
        "A condition other than `$# > 0` is reported.",
        THE_LOOP,
        ARITHMETIC_CONDITION_SPELLED_DIFFE,
    ),
    (
        CLI_002, 0,
        "A statement in the loop besides the `case` is reported.",
        THE_LOOP,
        "other-statement-in-the-loop",
    ),
    (
        CLI_002, 0,
        "`getopts` in `main` is reported.",
        THE_LOOP,
        "getopts",
    ),
    (
        CLI_002, 0,
        "`getopts` in another function is reported too.",
        THE_LOOP,
        "getopts-outside-main",
    ),
    (
        CLI_002, 0,
        "A different spelling of the same condition is accepted when it is "
        "`$# > 0`.",
        ARITHMETIC_CONDITION_SPELLED_DIFFE,
        ARITHMETIC_CONDITION_SPELLED_DIFFE,
    ),
    # CLI-003: the branches of the argument `case`.
    (
        CLI_003, 0,
        "A `case` with `-h | --help`, `--`, `-*` and `*` branches is "
        "accepted.",
        ALL_FOUR_BRANCHES,
        MISSING_BRANCHES,
    ),
    (
        CLI_003, 0,
        "Each missing branch is reported at the `case`.",
        ALL_FOUR_BRANCHES,
        MISSING_BRANCHES,
    ),
    (
        CLI_003, 0,
        "The `--` branch must be `shift` then `break`.",
        ALL_FOUR_BRANCHES,
        "double-dash-without-break",
    ),
    (
        CLI_003, 0,
        "The `-*` and `*` branches must call `die 2`.",
        ALL_FOUR_BRANCHES,
        "default-does-not-die",
    ),
    (
        CLI_003, 0,
        "A script with no argument `case` has nothing to check.",
        "no-case",
        MISSING_BRANCHES,
    ),
    # CLI-004: an option that takes a value checks one is there.
    (
        CLI_004, 0,
        "`(( $# >= 2 )) || die 2 '...'` as the first line of the branch is "
        "accepted.",
        CHECKED_FIRST,
        UNCHECKED,
    ),
    (
        CLI_004, 0,
        "A value-taking option with no check is reported.",
        CHECKED_FIRST,
        UNCHECKED,
    ),
    (
        CLI_004, 0,
        "A check that comes after the value is read is reported.",
        CHECKED_FIRST,
        "checked-after-reading",
    ),
    (
        CLI_004, 0,
        "The message must be a literal.",
        CHECKED_FIRST,
        "message-must-be-literal",
    ),
    (
        CLI_004, 0,
        "`${2:-}` counts as reading a value.",
        "default-value-form",
        UNCHECKED,
    ),
    (
        CLI_004, 0,
        "A flag that takes no value needs no check.",
        "flag-without-a-value-needs-no-check",
        UNCHECKED,
    ),
    (
        CLI_004, 0,
        "A check that dies with a status other than 2 is reported.",
        CHECKED_FIRST,
        "wrong-status-in-the-check",
    ),
    (
        CLI_004, 0,
        "A check written as `(( $# > 1 ))` is reported: the test is `(( $# "
        ">= 2 ))`.",
        CHECKED_FIRST,
        "check-is-not-the-canonical-test",
    ),
    # CLI-005: exit codes.
    (
        CLI_005, 0,
        "`exit` and `return` with 0, 1, 2 or an `EXIT_` constant are "
        "accepted.",
        STANDARD_CODES,
        ODD_CODE,
    ),
    (
        CLI_005, 0,
        "Another number, such as 7, is reported.",
        STANDARD_CODES,
        ODD_CODE,
    ),
    (
        CLI_005, 0,
        "A variable that is not the status in `die` is reported.",
        STANDARD_CODES,
        "variable-status",
    ),
    (
        CLI_005, 0,
        "`exit \"${status}\"` outside `die` is reported.",
        STANDARD_CODES,
        "exit-status-variable-outside-die",
    ),
    (
        CLI_005, 0,
        "A constant outside 3 to 125 is reported.",
        STANDARD_CODES,
        "constant-out-of-range",
    ),
    (
        CLI_005, 0,
        "A constant whose number is not in the header's `Exit codes:` line "
        "is reported.",
        STANDARD_CODES,
        "constant-not-in-header",
    ),
    (
        CLI_005, 0,
        "The number must appear as a whole number, not inside a longer one.",
        STANDARD_CODES,
        "constant-with-a-number-inside-a-longer-number",
    ),
    (
        CLI_005, 0,
        "`exit \"${status}\"` inside `die` is accepted.",
        "die-passes-the-status-on",
        "exit-status-variable-outside-die",
    ),
    (
        CLI_005, 0,
        "A bare `return` or `exit` is accepted.",
        "bare-return-and-exit",
        ODD_CODE,
    ),
    (
        CLI_005, 0,
        "The constants 3 and 125 are accepted.",
        "boundary-constants",
        "constant-above-125",
    ),
    (
        CLI_005, 0,
        "A constant of 2 is reported: 2 is the usage code.",
        STANDARD_CODES,
        "constant-below-3",
    ),
    (
        CLI_005, 0,
        "A constant of 126 is reported.",
        STANDARD_CODES,
        "constant-above-125",
    ),
    (
        CLI_005, 0,
        "`return $?` is reported.",
        STANDARD_CODES,
        "return-the-last-status",
    ),
    (
        CLI_005, 0,
        "`return` with a constant that is not declared is reported.",
        STANDARD_CODES,
        "undeclared-constant",
    ),
    (
        CLI_005, 0,
        "A number with a leading zero, such as `03`, is reported.",
        STANDARD_CODES,
        "leading-zero",
    ),
    # CLI-006: diagnostics go to standard error only from `log`.
    (
        CLI_006, 0,
        "`>&2` inside `log` and the version guard is accepted.",
        STDERR_IN_LOG,
        STDERR_ELSEWHERE,
    ),
    (
        CLI_006, 0,
        "`>&2` anywhere else is reported.",
        STDERR_IN_LOG,
        STDERR_ELSEWHERE,
    ),
    (
        CLI_006, 0,
        "`> /dev/stderr` is reported.",
        STDERR_IN_LOG,
        "dev-stderr",
    ),
    (
        CLI_006, 0,
        "`>> /dev/stderr` is reported.",
        STDERR_IN_LOG,
        "appending-to-dev-stderr",
    ),
    (
        CLI_006, 0,
        "`1>&2` is reported.",
        STDERR_IN_LOG,
        "one-and-two",
    ),
    (
        CLI_006, 0,
        "`2>&1` sends errors to standard output and is not output to "
        "standard error.",
        "two-to-one-is-not-stderr-output",
        STDERR_ELSEWHERE,
    ),
    (
        CLI_006, 0,
        "`>&2` inside `end_run_log` is accepted: it says where the log is "
        "(decision 024).",
        "end-run-log-says-where-the-log-is",
        STDERR_ELSEWHERE,
    ),
    # CLI-007: `exit` appears only in `die`.
    (
        CLI_007, 0,
        "`exit` inside `die` is accepted.",
        EXIT_IN_DIE,
        "exit-in-a-function",
    ),
    (
        CLI_007, 0,
        "`exit` in another function is reported.",
        EXIT_IN_DIE,
        "exit-in-a-function",
    ),
    (
        CLI_007, 0,
        "`exit` at the top level is reported.",
        EXIT_IN_DIE,
        "exit-at-top-level",
    ),
    (
        CLI_007, 0,
        "`exit` in a subshell is reported.",
        EXIT_IN_DIE,
        "exit-in-a-subshell",
    ),
    (
        CLI_007, 0,
        "`exit` in the version guard is accepted.",
        "version-guard-is-allowed",
        "exit-at-top-level",
    ),
    (
        CLI_007, 0,
        "`exit` in a command substitution is reported.",
        EXIT_IN_DIE,
        "exit-in-a-command-substitution",
    ),
    # CLI-008: every option has a long form.
    (
        CLI_008, 0,
        "A long option, with or without one short form, is accepted.",
        LONG_WITH_SHORT,
        SHORT_ONLY,
    ),
    (
        CLI_008, 0,
        "A short option with no long form is reported.",
        LONG_WITH_SHORT,
        SHORT_ONLY,
    ),
    (
        CLI_008, 0,
        "Capital letters in the long form are reported.",
        LONG_ONLY,
        "capitals",
    ),
    (
        CLI_008, 0,
        "An underscore in the long form is reported.",
        LONG_ONLY,
        "underscore",
    ),
    (
        CLI_008, 0,
        "`-h` with any long form other than `--help` is reported.",
        LONG_ONLY,
        "h-is-reserved",
    ),
    (
        CLI_008, 0,
        "Two short forms are reported.",
        LONG_WITH_SHORT,
        "two-short-forms",
    ),
    (
        CLI_008, 0,
        "Two long forms are accepted.",
        "two-long-forms-are-fine",
        SHORT_ONLY,
    ),
]
