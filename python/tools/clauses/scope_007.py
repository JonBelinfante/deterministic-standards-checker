# python-kind: library
"""The clauses of SCOPE-007, one for each statement."""

__all__ = ["CLAUSES"]

SCOPE_007 = "SCOPE-007"
ANOTHER_NAME = "another_name"
AN_ASSIGNMENT = "an_assignment"

CLAUSES = [
    (
        SCOPE_007,
        0,
        "Another name in the body is allowed.",
        ANOTHER_NAME,
        AN_ASSIGNMENT,
    ),
    (
        SCOPE_007,
        0,
        "A name set after the loop is allowed.",
        "a_name_set_after_the_loop",
        AN_ASSIGNMENT,
    ),
    (
        SCOPE_007,
        0,
        "A target that is only read is allowed.",
        "a_loop_target_used_only",
        AN_ASSIGNMENT,
    ),
    (
        SCOPE_007,
        0,
        "An assignment to the target fails.",
        ANOTHER_NAME,
        AN_ASSIGNMENT,
    ),
    (
        SCOPE_007,
        0,
        "An augmented assignment to the target fails.",
        ANOTHER_NAME,
        "an_augmented_assignment",
    ),
    (
        SCOPE_007,
        0,
        "An assignment to a part of a tuple target fails.",
        ANOTHER_NAME,
        "a_part_of_a_tuple",
    ),
]
