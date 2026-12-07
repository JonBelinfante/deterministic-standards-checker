# python-kind: library
"""The clauses of ERR-005, one for each statement."""

__all__ = ["CLAUSES"]

ERR_005 = "ERR-005"
A_CLEANUP = "a_cleanup"
A_RETURN_IN_FINALLY = "a_return_in_finally"

CLAUSES = [
    (
        ERR_005,
        0,
        "A cleanup in `finally` is allowed.",
        A_CLEANUP,
        A_RETURN_IN_FINALLY,
    ),
    (
        ERR_005,
        0,
        "A `return` in the body is allowed.",
        "a_return_in_the_body",
        A_RETURN_IN_FINALLY,
    ),
    (
        ERR_005,
        0,
        "A `return` in an inner function is allowed.",
        "a_return_in_an_inner_function",
        A_RETURN_IN_FINALLY,
    ),
    (
        ERR_005,
        0,
        "A `break` in a loop in `finally` is allowed.",
        "a_break_in_a_loop_in_finally",
        "a_break_in_finally",
    ),
    (
        ERR_005,
        0,
        "A `continue` in a loop in `finally` is allowed.",
        "a_continue_in_a_loop_in_finally",
        "a_continue_in_finally",
    ),
    (
        ERR_005,
        0,
        "A `try` with no `finally` is allowed.",
        "no_finally",
        A_RETURN_IN_FINALLY,
    ),
    (
        ERR_005,
        0,
        "A `return` in `finally` fails.",
        A_CLEANUP,
        A_RETURN_IN_FINALLY,
    ),
    (
        ERR_005,
        0,
        "A `break` in `finally` fails.",
        A_CLEANUP,
        "a_break_in_finally",
    ),
    (
        ERR_005,
        0,
        "A `continue` in `finally` fails.",
        A_CLEANUP,
        "a_continue_in_finally",
    ),
    (
        ERR_005,
        0,
        "A `return` in a nested block fails.",
        A_CLEANUP,
        "a_return_in_a_nested_block",
    ),
    (
        ERR_005,
        0,
        (
            "A `return` in the `finally` of `try` with `except*` "
            "fails."
        ),
        A_CLEANUP,
        "a_return_in_try_star",
    ),
    (
        ERR_005,
        0,
        "A `return` in a nested `finally` has one finding.",
        A_CLEANUP,
        "a_return_in_a_nested_finally",
    ),
]
