# python-kind: library
"""The clauses of IMP-007, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "IMP-007",
        0,
        "A type-checking block of imports is allowed.",
        "imports_only",
        "a_call",
    ),
    (
        "IMP-007",
        0,
        "A call in the block fails.",
        "imports_only",
        "a_call",
    ),
    (
        "IMP-007",
        0,
        "An assignment in the block fails.",
        "imports_only",
        "an_assignment",
    ),
    (
        "IMP-007",
        0,
        "A `pass` in the block fails.",
        "imports_only",
        "a_pass",
    ),
    (
        "IMP-007",
        0,
        "A function in the block fails.",
        "imports_only",
        "a_function",
    ),
    (
        "IMP-007",
        0,
        "Code in the `else` of the block fails.",
        "imports_only",
        "code_in_the_else",
    ),
    (
        "IMP-007",
        0,
        "The form `typing.TYPE_CHECKING` is a block too.",
        "the_attribute_form",
        "the_attribute_form_with_code",
    ),
    (
        "IMP-007",
        0,
        "Another `if` may hold code.",
        "another_if_may_hold_code",
        "an_assignment",
    ),
    (
        "IMP-007",
        0,
        "Every statement is reported.",
        "imports_only",
        "every_statement_is_reported",
    ),
    (
        "IMP-007",
        0,
        "A file with no block has nothing to judge.",
        "no_block",
        "an_assignment",
    ),
]
