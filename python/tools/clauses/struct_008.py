# python-kind: library
"""The clauses of STRUCT-008, one for each statement."""

__all__ = ["CLAUSES"]

STRUCT_008 = "STRUCT-008"
ALLOWED_STATEMENTS = "allowed_statements"
A_CALL = "a_call"

CLAUSES = [
    (
        STRUCT_008,
        0,
        (
            "Imports, constants, definitions and the guard may stand "
            "at module level."
        ),
        ALLOWED_STATEMENTS,
        A_CALL,
    ),
    (
        STRUCT_008,
        0,
        "A call at module level fails.",
        ALLOWED_STATEMENTS,
        A_CALL,
    ),
    (
        STRUCT_008,
        0,
        "A `for` loop at module level fails.",
        ALLOWED_STATEMENTS,
        "a_loop",
    ),
    (
        STRUCT_008,
        0,
        "A `while` loop at module level fails.",
        ALLOWED_STATEMENTS,
        "a_while_loop",
    ),
    (
        STRUCT_008,
        0,
        "An `if` at module level, other than the guard, fails.",
        ALLOWED_STATEMENTS,
        "an_if",
    ),
    (
        STRUCT_008,
        0,
        "A `try` at module level fails.",
        ALLOWED_STATEMENTS,
        "a_try",
    ),
    (
        STRUCT_008,
        0,
        "A `with` at module level fails.",
        ALLOWED_STATEMENTS,
        "a_with",
    ),
    (
        STRUCT_008,
        0,
        "A `pass` at module level fails.",
        ALLOWED_STATEMENTS,
        "a_pass",
    ),
    (
        STRUCT_008,
        0,
        "An assignment to an attribute at module level fails.",
        ALLOWED_STATEMENTS,
        "an_attribute_assignment",
    ),
    (
        STRUCT_008,
        0,
        "An assignment to an item at module level fails.",
        ALLOWED_STATEMENTS,
        "a_subscript_assignment",
    ),
    (
        STRUCT_008,
        0,
        "An augmented assignment at module level fails.",
        ALLOWED_STATEMENTS,
        "an_augmented_assignment",
    ),
    (
        STRUCT_008,
        0,
        "An `assert` at module level fails.",
        ALLOWED_STATEMENTS,
        "an_assert",
    ),
    (
        STRUCT_008,
        0,
        "A string after the docstring fails.",
        "a_docstring_first",
        "a_second_string",
    ),
    (
        STRUCT_008,
        0,
        "The guard is judged by STRUCT-003 and not here.",
        "a_guard_with_an_else",
        A_CALL,
    ),
    (
        STRUCT_008,
        0,
        "A library is not judged by this rule.",
        "a_library_is_not_judged",
        A_CALL,
    ),
]
