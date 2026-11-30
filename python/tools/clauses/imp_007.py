# python-kind: library
"""The clauses of IMP-007, one for each statement."""

__all__ = ["CLAUSES"]

IMP_007 = "IMP-007"
IMPORTS_ONLY = "imports_only"
AN_ASSIGNMENT = "an_assignment"

CLAUSES = [
    (
        IMP_007,
        0,
        "A type-checking block of imports is allowed.",
        IMPORTS_ONLY,
        "a_call",
    ),
    (
        IMP_007,
        0,
        "A call in the block fails.",
        IMPORTS_ONLY,
        "a_call",
    ),
    (
        IMP_007,
        0,
        "An assignment in the block fails.",
        IMPORTS_ONLY,
        AN_ASSIGNMENT,
    ),
    (
        IMP_007,
        0,
        "A `pass` in the block fails.",
        IMPORTS_ONLY,
        "a_pass",
    ),
    (
        IMP_007,
        0,
        "A function in the block fails.",
        IMPORTS_ONLY,
        "a_function",
    ),
    (
        IMP_007,
        0,
        "Code in the `else` of the block fails.",
        IMPORTS_ONLY,
        "code_in_the_else",
    ),
    (
        IMP_007,
        0,
        "The form `typing.TYPE_CHECKING` is a block too.",
        "the_attribute_form",
        "the_attribute_form_with_code",
    ),
    (
        IMP_007,
        0,
        "Another `if` may hold code.",
        "another_if_may_hold_code",
        AN_ASSIGNMENT,
    ),
    (
        IMP_007,
        0,
        "Every statement is reported.",
        IMPORTS_ONLY,
        "every_statement_is_reported",
    ),
    (
        IMP_007,
        0,
        "A file with no block has nothing to judge.",
        "no_block",
        AN_ASSIGNMENT,
    ),
]
