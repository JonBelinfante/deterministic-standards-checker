# python-kind: library
"""The clauses of SCOPE-002, one for each statement."""

__all__ = ["CLAUSES"]

SCOPE_002 = "SCOPE-002"
A_USED_LOCAL = "a_used_local"
AN_UNUSED_ASSIGNMENT = "an_unused_assignment"

CLAUSES = [
    (
        SCOPE_002,
        0,
        "A local that is used is allowed.",
        A_USED_LOCAL,
        AN_UNUSED_ASSIGNMENT,
    ),
    (
        SCOPE_002,
        0,
        "`_` is allowed.",
        "an_underscore",
        AN_UNUSED_ASSIGNMENT,
    ),
    (
        SCOPE_002,
        0,
        "A name that starts with `_` is allowed.",
        "a_private_name",
        AN_UNUSED_ASSIGNMENT,
    ),
    (
        SCOPE_002,
        0,
        "A local used in an inner function is allowed.",
        "used_in_an_inner_function",
        AN_UNUSED_ASSIGNMENT,
    ),
    (
        SCOPE_002,
        0,
        "A module-level name is allowed.",
        "a_module_level_name",
        AN_UNUSED_ASSIGNMENT,
    ),
    (
        SCOPE_002,
        0,
        "A parameter is allowed.",
        "a_parameter",
        AN_UNUSED_ASSIGNMENT,
    ),
    (
        SCOPE_002,
        0,
        "An unused assignment fails.",
        A_USED_LOCAL,
        AN_UNUSED_ASSIGNMENT,
    ),
    (
        SCOPE_002,
        0,
        "An unused unpacked name fails.",
        A_USED_LOCAL,
        "an_unused_unpacking",
    ),
    (
        SCOPE_002,
        0,
        "An unused `with` name fails.",
        A_USED_LOCAL,
        "an_unused_with_name",
    ),
    (
        SCOPE_002,
        0,
        "An unused exception name fails.",
        A_USED_LOCAL,
        "an_unused_exception_name",
    ),
    (
        SCOPE_002,
        0,
        "An unused annotated name fails.",
        A_USED_LOCAL,
        "an_unused_annotated_name",
    ),
]
