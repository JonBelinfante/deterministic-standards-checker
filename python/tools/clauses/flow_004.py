# python-kind: library
"""The clauses of FLOW-004, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "FLOW-004",
        0,
        "Three branches are allowed.",
        "three_branches",
        "four_branches",
    ),
    (
        "FLOW-004",
        0,
        "Four branches on one name fail.",
        "three_branches",
        "four_branches",
    ),
    (
        "FLOW-004",
        0,
        "Six branches on one name fail, once.",
        "three_branches",
        "six_branches",
    ),
    (
        "FLOW-004",
        0,
        "Four `isinstance` branches fail.",
        "three_branches",
        "four_isinstance_branches",
    ),
    (
        "FLOW-004",
        0,
        "Branches on a string literal fail.",
        "three_branches",
        "string_literals",
    ),
    (
        "FLOW-004",
        0,
        "A chain with an `else` fails.",
        "three_branches",
        "with_an_else",
    ),
    (
        "FLOW-004",
        0,
        "Equality and `isinstance` on one name fail together.",
        "three_branches",
        "a_mixed_chain_of_one_name",
    ),
    (
        "FLOW-004",
        0,
        "A `match` is allowed.",
        "a_match",
        "four_branches",
    ),
    (
        "FLOW-004",
        0,
        "Branches on different names are allowed.",
        "different_names",
        "four_branches",
    ),
    (
        "FLOW-004",
        0,
        (
            "Comparisons with values that are not literals are "
            "allowed."
        ),
        "not_literals",
        "four_branches",
    ),
    (
        "FLOW-004",
        0,
        "Other comparisons are allowed.",
        "other_comparisons",
        "four_branches",
    ),
]
