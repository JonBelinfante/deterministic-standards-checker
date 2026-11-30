# python-kind: library
"""The clauses of IDIOM-011, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "IDIOM-011",
        0,
        "A chained comparison is allowed.",
        "a_chain",
        "less_than",
    ),
    (
        "IDIOM-011",
        0,
        "Two comparisons with different middles are allowed.",
        "different_middles",
        "less_than",
    ),
    (
        "IDIOM-011",
        0,
        "An `or` is allowed.",
        "an_or",
        "less_than",
    ),
    (
        "IDIOM-011",
        0,
        "A test of equality is allowed.",
        "an_equality",
        "less_than",
    ),
    (
        "IDIOM-011",
        0,
        "Three joined parts are allowed.",
        "three_parts",
        "less_than",
    ),
    (
        "IDIOM-011",
        0,
        "`a < b and b < c` fails.",
        "a_chain",
        "less_than",
    ),
    (
        "IDIOM-011",
        0,
        "`a > b and b > c` fails.",
        "a_chain",
        "greater_than",
    ),
    (
        "IDIOM-011",
        0,
        "A mix of `<=` and `<` fails.",
        "a_chain",
        "mixed_operators",
    ),
    (
        "IDIOM-011",
        0,
        "A middle that is an expression fails.",
        "a_chain",
        "an_expression_in_the_middle",
    ),
]
