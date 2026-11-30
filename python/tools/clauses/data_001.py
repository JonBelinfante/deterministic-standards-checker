# python-kind: library
"""The clauses of DATA-001, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "DATA-001",
        0,
        "A `typing.NamedTuple` class is allowed.",
        "a_named_tuple_class",
        "a_namedtuple_call",
    ),
    (
        "DATA-001",
        0,
        "A call of `namedtuple` fails.",
        "a_named_tuple_class",
        "a_namedtuple_call",
    ),
    (
        "DATA-001",
        0,
        "A dotted `collections.namedtuple` fails.",
        "a_named_tuple_class",
        "a_dotted_call",
    ),
    (
        "DATA-001",
        0,
        "A call in a function fails.",
        "a_named_tuple_class",
        "in_a_function",
    ),
    (
        "DATA-001",
        0,
        "The functional `typing.NamedTuple` is allowed.",
        "the_functional_named_tuple",
        "a_namedtuple_call",
    ),
]
