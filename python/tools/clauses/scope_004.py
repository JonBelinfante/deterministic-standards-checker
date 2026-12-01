# python-kind: library
"""The clauses of SCOPE-004, one for each statement."""

__all__ = ["CLAUSES"]

SCOPE_004 = "SCOPE-004"
USED_BETWEEN = "used_between"
ASSIGNED_TWICE = "assigned_twice"

CLAUSES = [
    (
        SCOPE_004,
        0,
        "A name used between two assignments is allowed.",
        USED_BETWEEN,
        ASSIGNED_TWICE,
    ),
    (
        SCOPE_004,
        0,
        "A name set in both branches of an `if` is allowed.",
        "both_branches",
        ASSIGNED_TWICE,
    ),
    (
        SCOPE_004,
        0,
        "A name updated from its own value is allowed.",
        "an_update",
        "in_a_function",
    ),
    (
        SCOPE_004,
        0,
        "A name in another scope is allowed.",
        "another_scope",
        ASSIGNED_TWICE,
    ),
    (
        SCOPE_004,
        0,
        "Two different names are allowed.",
        "two_names",
        ASSIGNED_TWICE,
    ),
    (
        SCOPE_004,
        0,
        "A name assigned twice fails.",
        USED_BETWEEN,
        ASSIGNED_TWICE,
    ),
    (
        SCOPE_004,
        0,
        "A function defined twice fails.",
        USED_BETWEEN,
        "a_function_twice",
    ),
    (
        SCOPE_004,
        0,
        "A name assigned twice in a function fails.",
        USED_BETWEEN,
        "in_a_function",
    ),
    (
        SCOPE_004,
        0,
        "An import that is replaced fails.",
        USED_BETWEEN,
        "an_import_replaced",
    ),
]
