# python-kind: library
"""Clauses for PIP, FLO, ARR, FUN, HDC, HDR, REQ and CLI, part 6."""

__all__ = ["CLAUSES"]

CLI_008 = "CLI-008"
CLI_009 = "CLI-009"
CANONICAL = "canonical"
NO_SCRIPT_NAME = "no-script-name"

CLAUSES = [
    (
        CLI_008, 0,
        "Digits in the words of a long option are accepted.",
        "digits-in-words",
        "short-only",
    ),
    (
        CLI_008, 0,
        "Two hyphens in a row inside a long option are reported.",
        "long-with-short",
        "double-hyphen",
    ),
    (
        CLI_008, 0,
        "A hyphen at the end of a long option is reported.",
        "long-with-short",
        "trailing-hyphen",
    ),
    # CLI-009: SCRIPT_NAME, log, die and usage are canonical.
    (
        CLI_009, 0,
        "A script with the canonical `SCRIPT_NAME`, `log`, `die` and `usage` "
        "is accepted.",
        CANONICAL,
        NO_SCRIPT_NAME,
    ),
    (
        CLI_009, 0,
        "A missing `SCRIPT_NAME` is reported.",
        CANONICAL,
        NO_SCRIPT_NAME,
    ),
    (
        CLI_009, 0,
        "A `die` that is not the canonical text is reported.",
        CANONICAL,
        "changed-die",
    ),
    (
        CLI_009, 0,
        "A `usage` that does more than one `cat` of a quoted `USAGE` "
        "here-document is reported.",
        CANONICAL,
        "usage-with-echo",
    ),
    (
        CLI_009, 0,
        "A `usage` with a second command is reported.",
        CANONICAL,
        "usage-with-a-second-command",
    ),
    (
        CLI_009, 0,
        "A `usage` whose delimiter is unquoted is reported.",
        CANONICAL,
        "usage-with-an-unquoted-delimiter",
    ),
    (
        CLI_009, 0,
        "A function that is missing is left to STX-004.",
        "missing-functions-are-left-to-stx-004",
        "changed-die",
    ),
    (
        CLI_009, 0,
        "A library is not checked.",
        "library-not-applicable",
        NO_SCRIPT_NAME,
    ),
    (
        CLI_009, 0,
        "A `SCRIPT_NAME` that is not `\"${0##*/}\"` is reported.",
        CANONICAL,
        "script-name-from-basename",
    ),
]
