# python-kind: library
"""The clauses of ERR-001, one for each statement.

A `catch` clause with an empty body is a finding, at the `catch`
keyword, once for each such clause. A comment inside the body does not
make it non-empty. A `catch` of a `try` whose body is only one call of
`close()` is exempt, whatever the body of the `catch`; the exemption is
for every `catch` of that `try`. The rule is judged in files of every
kind.

Jon's readings (Q173, Q174): a body of only `;` is empty; the exempt
call is a call named `close` with no arguments, with or without a
receiver (`close(x)` is not exempt); a `try` with a resource header
whose body is only `close()` is exempt.
"""

__all__ = ["CLAUSES"]

ERR_001 = "ERR-001"
HANDLED = "handled_catch"
CLOSE_ONLY = "close_only_try"
NOT_PARSED = "not_parsed"

EMPTY_CATCH = "empty_catch"

CLAUSES = [
    (
        ERR_001,
        0,
        (
            "A `catch` clause with an empty body fails, at the `catch` "
            "keyword."
        ),
        HANDLED,
        EMPTY_CATCH,
    ),
    (
        ERR_001,
        0,
        "A body with only a line comment is still empty.",
        HANDLED,
        "comment_only_line",
    ),
    (
        ERR_001,
        0,
        "A body with only a block comment is still empty.",
        HANDLED,
        "comment_only_block",
    ),
    (
        ERR_001,
        0,
        "A multi-catch with an empty body is one finding.",
        HANDLED,
        "empty_multi_catch",
    ),
    (
        ERR_001,
        0,
        (
            "The `catch` of a `try` with a resource header is judged "
            "the same way."
        ),
        HANDLED,
        "try_with_resources_empty_catch",
    ),
    (
        ERR_001,
        0,
        (
            "A `catch` inside the body of another `catch` is judged on "
            "its own."
        ),
        HANDLED,
        "nested_in_catch",
    ),
    (
        ERR_001,
        0,
        (
            "A `catch` of a `try` whose body is only one call of "
            "`close()` is exempt; a `try` body of one other call is "
            "not."
        ),
        CLOSE_ONLY,
        "other_call_in_try",
    ),
    (
        ERR_001,
        0,
        (
            "A `try` body of `close()` and another statement is not "
            "exempt."
        ),
        CLOSE_ONLY,
        "close_with_other_statement",
    ),
    (
        ERR_001,
        0,
        "A `try` body of two calls of `close()` is not exempt.",
        CLOSE_ONLY,
        "two_close_calls",
    ),
    (
        ERR_001,
        0,
        (
            "A `close()` inside an `if` is not the whole body of the "
            "`try`, and is not exempt."
        ),
        CLOSE_ONLY,
        "close_in_if",
    ),
    (
        ERR_001,
        0,
        (
            "Every `catch` of an exempt `try` is exempt; without the "
            "exemption each empty `catch` is a finding of its own."
        ),
        "close_only_try_two_catches",
        "two_empty_catches",
    ),
    (
        ERR_001,
        0,
        (
            "An empty `if`, `else`, `finally`, lambda body or method "
            "body is not a `catch` and is not judged."
        ),
        "empty_other_blocks",
        EMPTY_CATCH,
    ),
    (
        ERR_001,
        0,
        "A file of kind application is judged.",
        HANDLED,
        "application_kind",
    ),
    (
        ERR_001,
        0,
        "A file of kind test is judged.",
        HANDLED,
        "test_kind",
    ),
    (
        ERR_001,
        0,
        "A file with no valid kind line is judged too.",
        HANDLED,
        "no_kind_line",
    ),
    (
        ERR_001,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        EMPTY_CATCH,
    ),
    (
        ERR_001,
        0,
        "A body of only an empty statement, `;`, is empty.",
        HANDLED,
        "semicolon_body",
    ),
    (
        ERR_001,
        0,
        (
            "A call of `close` with an argument is not `close()`: the "
            "`try` is not exempt."
        ),
        CLOSE_ONLY,
        "close_with_argument",
    ),
    (
        ERR_001,
        0,
        (
            "An unqualified `close()` as the only statement of the "
            "`try` is exempt."
        ),
        "close_unqualified",
        EMPTY_CATCH,
    ),
    (
        ERR_001,
        0,
        (
            "A `try` with a resource header whose body is only "
            "`close()` is exempt."
        ),
        "close_only_try_with_resources",
        "try_with_resources_empty_catch",
    ),
]
