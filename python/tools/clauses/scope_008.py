# python-kind: library
"""The clauses of SCOPE-008, one for each statement."""

__all__ = ["CLAUSES"]

SCOPE_008 = "SCOPE-008"
A_USED_VARIABLE = "a_used_variable"
AN_UNUSED_VARIABLE = "an_unused_variable"

CLAUSES = [
    (
        SCOPE_008,
        0,
        "A variable that is used is allowed.",
        A_USED_VARIABLE,
        AN_UNUSED_VARIABLE,
    ),
    (
        SCOPE_008,
        0,
        "`_` is allowed.",
        "an_underscore",
        AN_UNUSED_VARIABLE,
    ),
    (
        SCOPE_008,
        0,
        "A variable used after the loop is allowed.",
        "a_variable_used_after_the_loop",
        AN_UNUSED_VARIABLE,
    ),
    (
        SCOPE_008,
        0,
        "A tuple with both parts used is allowed.",
        "both_parts_used",
        "an_unused_part",
    ),
    (
        SCOPE_008,
        0,
        "A variable that is not used fails.",
        A_USED_VARIABLE,
        AN_UNUSED_VARIABLE,
    ),
    (
        SCOPE_008,
        0,
        "A part of a tuple that is not used fails.",
        A_USED_VARIABLE,
        "an_unused_part",
    ),
    (
        SCOPE_008,
        0,
        "A variable at module level that is not used fails.",
        A_USED_VARIABLE,
        "an_unused_variable_at_module_level",
    ),
]
