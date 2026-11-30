# python-kind: library
"""The clauses of LAY-012, one for each statement."""

__all__ = ["CLAUSES"]

LAY_012 = "LAY-012"
A_PARENTHESISED_TUPLE = "a_parenthesised_tuple"
NO_BRACKETS = "no_brackets"

CLAUSES = [
    (
        LAY_012,
        0,
        "A tuple of one element has brackets.",
        A_PARENTHESISED_TUPLE,
        NO_BRACKETS,
    ),
    (
        LAY_012,
        0,
        "A tuple of other sizes is not judged.",
        "tuples_of_other_sizes",
        NO_BRACKETS,
    ),
    (
        LAY_012,
        0,
        (
            "A name in brackets, or a call with a trailing comma, is "
            "not a tuple."
        ),
        "not_a_tuple",
        NO_BRACKETS,
    ),
    (
        LAY_012,
        0,
        "A tuple in a `return` has brackets.",
        A_PARENTHESISED_TUPLE,
        "in_a_return",
    ),
    (
        LAY_012,
        0,
        "A tuple that is a target has brackets.",
        A_PARENTHESISED_TUPLE,
        "in_a_target",
    ),
    (
        LAY_012,
        0,
        "A tuple in a subscript has brackets.",
        A_PARENTHESISED_TUPLE,
        "in_a_subscript",
    ),
    (
        LAY_012,
        0,
        "A starred target of one has brackets.",
        A_PARENTHESISED_TUPLE,
        "a_starred_target",
    ),
    (
        LAY_012,
        0,
        "Every tuple is reported.",
        A_PARENTHESISED_TUPLE,
        "every_tuple_is_reported",
    ),
    (
        LAY_012,
        0,
        "A tuple inside a tuple has its own brackets.",
        "a_tuple_inside_a_tuple",
        NO_BRACKETS,
    ),
    (
        LAY_012,
        0,
        "Brackets inside the element do not matter.",
        "brackets_inside_a_tuple_of_one",
        NO_BRACKETS,
    ),
]
