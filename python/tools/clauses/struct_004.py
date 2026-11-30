# python-kind: library
"""The clauses of STRUCT-004, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "STRUCT-004",
        0,
        (
            "Imports, constants, definitions and `__all__` may stand "
            "at module level."
        ),
        "allowed_statements",
        "a_call",
    ),
    (
        "STRUCT-004",
        0,
        "A library has no `__main__` guard.",
        "allowed_statements",
        "a_guard",
    ),
    (
        "STRUCT-004",
        0,
        "A guard written the other way round is still a guard.",
        "allowed_statements",
        "a_guard_written_the_other_way",
    ),
    (
        "STRUCT-004",
        0,
        "A call at module level fails.",
        "allowed_statements",
        "a_call",
    ),
    (
        "STRUCT-004",
        0,
        "A loop at module level fails.",
        "allowed_statements",
        "a_loop",
    ),
    (
        "STRUCT-004",
        0,
        "An `if`, other than `if TYPE_CHECKING:`, fails.",
        "allowed_statements",
        "an_if",
    ),
    (
        "STRUCT-004",
        0,
        "A `try` at module level fails.",
        "allowed_statements",
        "a_try",
    ),
    (
        "STRUCT-004",
        0,
        "A `with` at module level fails.",
        "allowed_statements",
        "a_with",
    ),
    (
        "STRUCT-004",
        0,
        "An assignment to an attribute fails.",
        "allowed_statements",
        "an_attribute_assignment",
    ),
    (
        "STRUCT-004",
        0,
        "An augmented assignment, other than to `__all__`, fails.",
        "allowed_statements",
        "an_augmented_assignment",
    ),
    (
        "STRUCT-004",
        0,
        "A string after the docstring fails.",
        "allowed_statements",
        "a_second_string",
    ),
    (
        "STRUCT-004",
        0,
        "A test is judged like a library.",
        "a_test_with_definitions",
        "a_call_in_a_test",
    ),
    (
        "STRUCT-004",
        0,
        "Each fault is reported, in the order of the file.",
        "allowed_statements",
        "two_faults",
    ),
]
