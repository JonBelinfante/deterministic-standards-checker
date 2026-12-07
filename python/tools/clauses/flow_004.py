# python-kind: library
"""The clauses of FLOW-004, one for each statement."""

__all__ = ["CLAUSES"]

FLOW_004 = "FLOW-004"
THREE_BRANCHES = "three_branches"
FOUR_BRANCHES = "four_branches"

CLAUSES = [
    (
        FLOW_004,
        0,
        "Three branches are allowed.",
        THREE_BRANCHES,
        FOUR_BRANCHES,
    ),
    (
        FLOW_004,
        0,
        "Four branches on one name fail.",
        THREE_BRANCHES,
        FOUR_BRANCHES,
    ),
    (
        FLOW_004,
        0,
        "Six branches on one name fail, once.",
        THREE_BRANCHES,
        "six_branches",
    ),
    (
        FLOW_004,
        0,
        "Four `isinstance` branches fail.",
        THREE_BRANCHES,
        "four_isinstance_branches",
    ),
    (
        FLOW_004,
        0,
        "Branches on a string literal fail.",
        THREE_BRANCHES,
        "string_literals",
    ),
    (
        FLOW_004,
        0,
        "A chain with an `else` fails.",
        THREE_BRANCHES,
        "with_an_else",
    ),
    (
        FLOW_004,
        0,
        "Equality and `isinstance` on one name fail together.",
        THREE_BRANCHES,
        "a_mixed_chain_of_one_name",
    ),
    (
        FLOW_004,
        0,
        "A `match` is allowed.",
        "a_match",
        FOUR_BRANCHES,
    ),
    (
        FLOW_004,
        0,
        "Branches on different names are allowed.",
        "different_names",
        FOUR_BRANCHES,
    ),
    (
        FLOW_004,
        0,
        (
            "Comparisons with values that are not literals are "
            "allowed."
        ),
        "not_literals",
        FOUR_BRANCHES,
    ),
    (
        FLOW_004,
        0,
        "Other comparisons are allowed.",
        "other_comparisons",
        FOUR_BRANCHES,
    ),
]
