# python-kind: library
"""The clauses of ERR-003, one for each statement."""

__all__ = ["CLAUSES"]

ERR_003 = "ERR-003"
A_HANDLER_THAT_RETURNS = "a_handler_that_returns"
A_HANDLER_WITH_PASS = "a_handler_with_pass"

CLAUSES = [
    (
        ERR_003,
        0,
        "A handler that returns is allowed.",
        A_HANDLER_THAT_RETURNS,
        A_HANDLER_WITH_PASS,
    ),
    (
        ERR_003,
        0,
        "A handler that prints is allowed.",
        "a_handler_that_prints",
        A_HANDLER_WITH_PASS,
    ),
    (
        ERR_003,
        0,
        "A handler that raises is allowed.",
        "a_handler_that_raises",
        A_HANDLER_WITH_PASS,
    ),
    (
        ERR_003,
        0,
        "`pass` with another statement is allowed.",
        "pass_and_another_statement",
        A_HANDLER_WITH_PASS,
    ),
    (
        ERR_003,
        0,
        "A string statement is allowed.",
        "a_string_statement",
        A_HANDLER_WITH_PASS,
    ),
    (
        ERR_003,
        0,
        "A handler with only `pass` fails.",
        A_HANDLER_THAT_RETURNS,
        A_HANDLER_WITH_PASS,
    ),
    (
        ERR_003,
        0,
        "A handler with only `...` fails.",
        A_HANDLER_THAT_RETURNS,
        "a_handler_with_an_ellipsis",
    ),
    (
        ERR_003,
        0,
        "A handler with only `continue` fails.",
        A_HANDLER_THAT_RETURNS,
        "a_handler_with_continue",
    ),
    (
        ERR_003,
        0,
        "A handler with `pass` and `...` fails.",
        A_HANDLER_THAT_RETURNS,
        "pass_and_an_ellipsis",
    ),
    (
        ERR_003,
        0,
        "A bare handler with only `pass` fails.",
        A_HANDLER_THAT_RETURNS,
        "a_bare_handler_with_pass",
    ),
]
