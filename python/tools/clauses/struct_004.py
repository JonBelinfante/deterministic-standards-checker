# python-kind: library
"""The clauses of STRUCT-004, one for each statement."""

__all__ = ["CLAUSES"]

STRUCT_004 = "STRUCT-004"
ALLOWED_STATEMENTS = "allowed_statements"

CLAUSES = [
    (
        STRUCT_004,
        0,
        (
            "Imports, constants, definitions and `__all__` may stand "
            "at module level."
        ),
        ALLOWED_STATEMENTS,
        "a_call",
    ),
    (
        STRUCT_004,
        0,
        "A library has no `__main__` guard.",
        ALLOWED_STATEMENTS,
        "a_guard",
    ),
    (
        STRUCT_004,
        0,
        "A guard written the other way round is still a guard.",
        ALLOWED_STATEMENTS,
        "a_guard_written_the_other_way",
    ),
    (
        STRUCT_004,
        0,
        "A call at module level fails.",
        ALLOWED_STATEMENTS,
        "a_call",
    ),
    (
        STRUCT_004,
        0,
        "A loop at module level fails.",
        ALLOWED_STATEMENTS,
        "a_loop",
    ),
    (
        STRUCT_004,
        0,
        "An `if`, other than `if TYPE_CHECKING:`, fails.",
        ALLOWED_STATEMENTS,
        "an_if",
    ),
    (
        STRUCT_004,
        0,
        "A `try` at module level fails.",
        ALLOWED_STATEMENTS,
        "a_try",
    ),
    (
        STRUCT_004,
        0,
        "A `with` at module level fails.",
        ALLOWED_STATEMENTS,
        "a_with",
    ),
    (
        STRUCT_004,
        0,
        "An assignment to an attribute fails.",
        ALLOWED_STATEMENTS,
        "an_attribute_assignment",
    ),
    (
        STRUCT_004,
        0,
        "An augmented assignment, other than to `__all__`, fails.",
        ALLOWED_STATEMENTS,
        "an_augmented_assignment",
    ),
    (
        STRUCT_004,
        0,
        "A string after the docstring fails.",
        ALLOWED_STATEMENTS,
        "a_second_string",
    ),
    (
        STRUCT_004,
        0,
        "A test is judged like a library.",
        "a_test_with_definitions",
        "a_call_in_a_test",
    ),
    (
        STRUCT_004,
        0,
        "Each fault is reported, in the order of the file.",
        ALLOWED_STATEMENTS,
        "two_faults",
    ),
]
