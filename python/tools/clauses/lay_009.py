# python-kind: library
"""The clauses of LAY-009, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "LAY-009",
        0,
        "Each statement is on its own line.",
        "one_statement_per_line",
        "a_semicolon_between_statements",
    ),
    (
        "LAY-009",
        0,
        "A semicolon at the end of a line fails.",
        "one_statement_per_line",
        "a_trailing_semicolon",
    ),
    (
        "LAY-009",
        0,
        "Two semicolons are two findings.",
        "one_statement_per_line",
        "two_semicolons",
    ),
    (
        "LAY-009",
        0,
        "A semicolon in a string or a comment is text.",
        "a_semicolon_in_a_string_or_a_comment",
        "a_semicolon_between_statements",
    ),
    (
        "LAY-009",
        0,
        (
            "A colon in a dict, a lambda, a slice or an annotation is "
            "not a header."
        ),
        "colons_that_are_not_headers",
        "an_if_with_a_body",
    ),
    (
        "LAY-009",
        0,
        "An `if` has its body on the next line.",
        "one_statement_per_line",
        "an_if_with_a_body",
    ),
    (
        "LAY-009",
        0,
        "An `elif` has its body on the next line.",
        "one_statement_per_line",
        "an_elif_with_a_body",
    ),
    (
        "LAY-009",
        0,
        "An `else` has its body on the next line.",
        "one_statement_per_line",
        "an_else_with_a_body",
    ),
    (
        "LAY-009",
        0,
        "A `for` has its body on the next line.",
        "one_statement_per_line",
        "a_for_with_a_body",
    ),
    (
        "LAY-009",
        0,
        "A `while` has its body on the next line.",
        "one_statement_per_line",
        "a_while_with_a_body",
    ),
    (
        "LAY-009",
        0,
        "A `with` has its body on the next line.",
        "one_statement_per_line",
        "a_with_with_a_body",
    ),
    (
        "LAY-009",
        0,
        "A `try` has its body on the next line.",
        "one_statement_per_line",
        "a_try_with_a_body",
    ),
    (
        "LAY-009",
        0,
        "An `except` has its body on the next line.",
        "one_statement_per_line",
        "an_except_with_a_body",
    ),
    (
        "LAY-009",
        0,
        "A `finally` has its body on the next line.",
        "one_statement_per_line",
        "a_finally_with_a_body",
    ),
    (
        "LAY-009",
        0,
        "A `def` has its body on the next line.",
        "one_statement_per_line",
        "a_def_with_a_body",
    ),
    (
        "LAY-009",
        0,
        "An `async def` has its body on the next line.",
        "one_statement_per_line",
        "an_async_def_with_a_body",
    ),
    (
        "LAY-009",
        0,
        "A `class` has its body on the next line.",
        "one_statement_per_line",
        "a_class_with_a_body",
    ),
    (
        "LAY-009",
        0,
        "The colon of the header is found after the annotations.",
        "a_def_with_annotations",
        "a_body_with_annotations_in_the_header",
    ),
    (
        "LAY-009",
        0,
        "A body and a semicolon are both reported.",
        "one_statement_per_line",
        "a_body_and_a_semicolon",
    ),
]
