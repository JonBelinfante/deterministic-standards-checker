# python-kind: library
"""The clauses of STRUCT-008, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "STRUCT-008",
        0,
        (
            "Imports, constants, definitions and the guard may stand "
            "at module level."
        ),
        "allowed_statements",
        "a_call",
    ),
    (
        "STRUCT-008",
        0,
        "A call at module level fails.",
        "allowed_statements",
        "a_call",
    ),
    (
        "STRUCT-008",
        0,
        "A `for` loop at module level fails.",
        "allowed_statements",
        "a_loop",
    ),
    (
        "STRUCT-008",
        0,
        "A `while` loop at module level fails.",
        "allowed_statements",
        "a_while_loop",
    ),
    (
        "STRUCT-008",
        0,
        "An `if` at module level, other than the guard, fails.",
        "allowed_statements",
        "an_if",
    ),
    (
        "STRUCT-008",
        0,
        "A `try` at module level fails.",
        "allowed_statements",
        "a_try",
    ),
    (
        "STRUCT-008",
        0,
        "A `with` at module level fails.",
        "allowed_statements",
        "a_with",
    ),
    (
        "STRUCT-008",
        0,
        "A `pass` at module level fails.",
        "allowed_statements",
        "a_pass",
    ),
    (
        "STRUCT-008",
        0,
        "An assignment to an attribute at module level fails.",
        "allowed_statements",
        "an_attribute_assignment",
    ),
    (
        "STRUCT-008",
        0,
        "An assignment to an item at module level fails.",
        "allowed_statements",
        "a_subscript_assignment",
    ),
    (
        "STRUCT-008",
        0,
        "An augmented assignment at module level fails.",
        "allowed_statements",
        "an_augmented_assignment",
    ),
    (
        "STRUCT-008",
        0,
        "An `assert` at module level fails.",
        "allowed_statements",
        "an_assert",
    ),
    (
        "STRUCT-008",
        0,
        "A string after the docstring fails.",
        "a_docstring_first",
        "a_second_string",
    ),
    (
        "STRUCT-008",
        0,
        "The guard is judged by STRUCT-003 and not here.",
        "a_guard_with_an_else",
        "a_call",
    ),
    (
        "STRUCT-008",
        0,
        "A library is not judged by this rule.",
        "a_library_is_not_judged",
        "a_call",
    ),
]
