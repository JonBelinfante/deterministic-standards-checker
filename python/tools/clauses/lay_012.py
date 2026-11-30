# python-kind: library
"""The clauses of LAY-012, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "LAY-012",
        0,
        "A tuple of one element has brackets.",
        "a_parenthesised_tuple",
        "no_brackets",
    ),
    (
        "LAY-012",
        0,
        "A tuple of other sizes is not judged.",
        "tuples_of_other_sizes",
        "no_brackets",
    ),
    (
        "LAY-012",
        0,
        (
            "A name in brackets, or a call with a trailing comma, is "
            "not a tuple."
        ),
        "not_a_tuple",
        "no_brackets",
    ),
    (
        "LAY-012",
        0,
        "A tuple in a `return` has brackets.",
        "a_parenthesised_tuple",
        "in_a_return",
    ),
    (
        "LAY-012",
        0,
        "A tuple that is a target has brackets.",
        "a_parenthesised_tuple",
        "in_a_target",
    ),
    (
        "LAY-012",
        0,
        "A tuple in a subscript has brackets.",
        "a_parenthesised_tuple",
        "in_a_subscript",
    ),
    (
        "LAY-012",
        0,
        "A starred target of one has brackets.",
        "a_parenthesised_tuple",
        "a_starred_target",
    ),
    (
        "LAY-012",
        0,
        "Every tuple is reported.",
        "a_parenthesised_tuple",
        "every_tuple_is_reported",
    ),
    (
        "LAY-012",
        0,
        "A tuple inside a tuple has its own brackets.",
        "a_tuple_inside_a_tuple",
        "no_brackets",
    ),
    (
        "LAY-012",
        0,
        "Brackets inside the element do not matter.",
        "brackets_inside_a_tuple_of_one",
        "no_brackets",
    ),
]
