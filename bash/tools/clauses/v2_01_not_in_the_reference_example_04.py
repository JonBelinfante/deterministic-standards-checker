# python-kind: library
"""Clauses of v2_01_not_in_the_reference_example, part 4."""

__all__ = ["CLAUSES"]

TIR_004 = "TIR-004"
THE_SMALL_MAIN = "the-small-main"
WSP_007 = "WSP-007"
ONE_SPACE_BEFORE_BACKSLASH = "one-space-before-backslash"

CLAUSES = [
    (
        "TIR-003", 0,
        "A script that is not small is not checked by this rule.",
        "medium-script-is-not-checked",
        "no-run-log-constant",
    ),
    (
        "TIR-003", 0,
        "A small script with no `log` function is left to STX-004.",
        "missing-log-function-left-to-stx-004",
        "full-log-in-a-small-script",
    ),
    # TIR-004: a small script's `main` is one `case` with three
    # branches.
    (
        TIR_004, 0,
        "A small `main` with an argument loop is reported.",
        THE_SMALL_MAIN,
        "loop-in-main",
    ),
    (
        TIR_004, 0,
        "A `local` line before the `case` is reported.",
        THE_SMALL_MAIN,
        "local-before-the-case",
    ),
    (
        TIR_004, 0,
        "A fourth branch is reported.",
        THE_SMALL_MAIN,
        "four-branches",
    ),
    (
        TIR_004, 0,
        "The `-h | --help` branch must be `usage` alone.",
        THE_SMALL_MAIN,
        "help-does-more",
    ),
    (
        TIR_004, 0,
        "The `-*` branch must be `die 2 \"unknown option: ${1} (try "
        "--help)\"`.",
        THE_SMALL_MAIN,
        "wrong-unknown-option-message",
    ),
    (
        TIR_004, 0,
        "The branches must be in the order `-h | --help`, `-*`, `*`.",
        THE_SMALL_MAIN,
        "branches-out-of-order",
    ),
    (
        TIR_004, 0,
        "The `*)` branch must run the script and cannot be empty.",
        THE_SMALL_MAIN,
        "empty-default-branch",
    ),
    (
        TIR_004, 0,
        "The `case` must be on `\"${1:-}\"`.",
        THE_SMALL_MAIN,
        "case-on-the-wrong-word",
    ),
    (
        TIR_004, 0,
        "A small script with no `main` is left to STX-003.",
        "no-main-left-to-stx-003",
        "loop-in-main",
    ),
    # WSP-007: a continuation backslash has one space before it and
    # nothing after it.
    (
        WSP_007, 0,
        "A backslash with no space before it is reported.",
        ONE_SPACE_BEFORE_BACKSLASH,
        "no-space-before-backslash",
    ),
    (
        WSP_007, 0,
        "A backslash with two spaces before it is reported.",
        ONE_SPACE_BEFORE_BACKSLASH,
        "two-spaces-before-backslash",
    ),
    (
        WSP_007, 0,
        "A backslash followed by a space is reported.",
        ONE_SPACE_BEFORE_BACKSLASH,
        "space-after-backslash",
    ),
]
