# python-kind: library
"""The clauses of IDIOM-011, one for each statement."""

__all__ = ["CLAUSES"]

IDIOM_011 = "IDIOM-011"
A_CHAIN = "a_chain"
LESS_THAN = "less_than"

CLAUSES = [
    (
        IDIOM_011,
        0,
        "A chained comparison is allowed.",
        A_CHAIN,
        LESS_THAN,
    ),
    (
        IDIOM_011,
        0,
        "Two comparisons with different middles are allowed.",
        "different_middles",
        LESS_THAN,
    ),
    (
        IDIOM_011,
        0,
        "An `or` is allowed.",
        "an_or",
        LESS_THAN,
    ),
    (
        IDIOM_011,
        0,
        "A test of equality is allowed.",
        "an_equality",
        LESS_THAN,
    ),
    (
        IDIOM_011,
        0,
        "Three joined parts are allowed.",
        "three_parts",
        LESS_THAN,
    ),
    (
        IDIOM_011,
        0,
        "`a < b and b < c` fails.",
        A_CHAIN,
        LESS_THAN,
    ),
    (
        IDIOM_011,
        0,
        "`a > b and b > c` fails.",
        A_CHAIN,
        "greater_than",
    ),
    (
        IDIOM_011,
        0,
        "A mix of `<=` and `<` fails.",
        A_CHAIN,
        "mixed_operators",
    ),
    (
        IDIOM_011,
        0,
        "A middle that is an expression fails.",
        A_CHAIN,
        "an_expression_in_the_middle",
    ),
]
