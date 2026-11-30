# python-kind: library
"""The clauses of LAY-009, one for each statement."""

__all__ = ["CLAUSES"]

LAY_009 = "LAY-009"
ONE_STATEMENT_PER_LINE = "one_statement_per_line"

CLAUSES = [
    (
        LAY_009,
        0,
        "Each statement is on its own line.",
        ONE_STATEMENT_PER_LINE,
        "a_semicolon_between_statements",
    ),
    (
        LAY_009,
        0,
        "A semicolon at the end of a line fails.",
        ONE_STATEMENT_PER_LINE,
        "a_trailing_semicolon",
    ),
    (
        LAY_009,
        0,
        "Two semicolons are two findings.",
        ONE_STATEMENT_PER_LINE,
        "two_semicolons",
    ),
    (
        LAY_009,
        0,
        "A semicolon in a string or a comment is text.",
        "a_semicolon_in_a_string_or_a_comment",
        "a_semicolon_between_statements",
    ),
    (
        LAY_009,
        0,
        (
            "A colon in a dict, a lambda, a slice or an annotation is "
            "not a header."
        ),
        "colons_that_are_not_headers",
        "an_if_with_a_body",
    ),
    (
        LAY_009,
        0,
        "An `if` has its body on the next line.",
        ONE_STATEMENT_PER_LINE,
        "an_if_with_a_body",
    ),
    (
        LAY_009,
        0,
        "An `elif` has its body on the next line.",
        ONE_STATEMENT_PER_LINE,
        "an_elif_with_a_body",
    ),
    (
        LAY_009,
        0,
        "An `else` has its body on the next line.",
        ONE_STATEMENT_PER_LINE,
        "an_else_with_a_body",
    ),
    (
        LAY_009,
        0,
        "A `for` has its body on the next line.",
        ONE_STATEMENT_PER_LINE,
        "a_for_with_a_body",
    ),
    (
        LAY_009,
        0,
        "A `while` has its body on the next line.",
        ONE_STATEMENT_PER_LINE,
        "a_while_with_a_body",
    ),
    (
        LAY_009,
        0,
        "A `with` has its body on the next line.",
        ONE_STATEMENT_PER_LINE,
        "a_with_with_a_body",
    ),
    (
        LAY_009,
        0,
        "A `try` has its body on the next line.",
        ONE_STATEMENT_PER_LINE,
        "a_try_with_a_body",
    ),
    (
        LAY_009,
        0,
        "An `except` has its body on the next line.",
        ONE_STATEMENT_PER_LINE,
        "an_except_with_a_body",
    ),
    (
        LAY_009,
        0,
        "A `finally` has its body on the next line.",
        ONE_STATEMENT_PER_LINE,
        "a_finally_with_a_body",
    ),
    (
        LAY_009,
        0,
        "A `def` has its body on the next line.",
        ONE_STATEMENT_PER_LINE,
        "a_def_with_a_body",
    ),
    (
        LAY_009,
        0,
        "An `async def` has its body on the next line.",
        ONE_STATEMENT_PER_LINE,
        "an_async_def_with_a_body",
    ),
    (
        LAY_009,
        0,
        "A `class` has its body on the next line.",
        ONE_STATEMENT_PER_LINE,
        "a_class_with_a_body",
    ),
    (
        LAY_009,
        0,
        "The colon of the header is found after the annotations.",
        "a_def_with_annotations",
        "a_body_with_annotations_in_the_header",
    ),
    (
        LAY_009,
        0,
        "A body and a semicolon are both reported.",
        ONE_STATEMENT_PER_LINE,
        "a_body_and_a_semicolon",
    ),
]
