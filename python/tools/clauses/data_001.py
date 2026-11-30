# python-kind: library
"""The clauses of DATA-001, one for each statement."""

__all__ = ["CLAUSES"]

DATA_001 = "DATA-001"
A_NAMED_TUPLE_CLASS = "a_named_tuple_class"
A_NAMEDTUPLE_CALL = "a_namedtuple_call"

CLAUSES = [
    (
        DATA_001,
        0,
        "A `typing.NamedTuple` class is allowed.",
        A_NAMED_TUPLE_CLASS,
        A_NAMEDTUPLE_CALL,
    ),
    (
        DATA_001,
        0,
        "A call of `namedtuple` fails.",
        A_NAMED_TUPLE_CLASS,
        A_NAMEDTUPLE_CALL,
    ),
    (
        DATA_001,
        0,
        "A dotted `collections.namedtuple` fails.",
        A_NAMED_TUPLE_CLASS,
        "a_dotted_call",
    ),
    (
        DATA_001,
        0,
        "A call in a function fails.",
        A_NAMED_TUPLE_CLASS,
        "in_a_function",
    ),
    (
        DATA_001,
        0,
        "The functional `typing.NamedTuple` is allowed.",
        "the_functional_named_tuple",
        A_NAMEDTUPLE_CALL,
    ),
]
