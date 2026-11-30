# python-kind: library
"""The clauses of TYPE-009, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "TYPE-009",
        0,
        "A generic type has its parameters.",
        "parameterised",
        "a_bare_list",
    ),
    (
        "TYPE-009",
        0,
        "A bare `dict` fails.",
        "parameterised",
        "a_bare_dict",
    ),
    (
        "TYPE-009",
        0,
        "A bare `set` fails.",
        "parameterised",
        "a_bare_set",
    ),
    (
        "TYPE-009",
        0,
        "A bare `frozenset` fails.",
        "parameterised",
        "a_bare_frozenset",
    ),
    (
        "TYPE-009",
        0,
        "A bare `tuple` fails.",
        "parameterised",
        "a_bare_tuple",
    ),
    (
        "TYPE-009",
        0,
        "A bare `type` fails.",
        "parameterised",
        "a_bare_type",
    ),
    (
        "TYPE-009",
        0,
        "A bare `Sequence` fails.",
        "parameterised",
        "a_bare_sequence",
    ),
    (
        "TYPE-009",
        0,
        "A bare `Callable` fails.",
        "parameterised",
        "a_bare_callable",
    ),
    (
        "TYPE-009",
        0,
        "A dotted bare generic fails.",
        "parameterised",
        "a_dotted_bare_generic",
    ),
    (
        "TYPE-009",
        0,
        "A bare return annotation fails.",
        "parameterised",
        "a_bare_return",
    ),
    (
        "TYPE-009",
        0,
        "A bare variable annotation fails.",
        "parameterised",
        "a_bare_variable_annotation",
    ),
    (
        "TYPE-009",
        0,
        "A bare generic inside a generic fails.",
        "parameterised",
        "a_bare_generic_inside_a_generic",
    ),
    (
        "TYPE-009",
        0,
        "A bare member of a union fails.",
        "parameterised",
        "a_bare_member_of_a_union",
    ),
    (
        "TYPE-009",
        0,
        "A bare name in code is not an annotation.",
        "bare_names_in_code",
        "a_bare_list",
    ),
    (
        "TYPE-009",
        0,
        "`tuple[()]` has its parameters.",
        "an_empty_tuple_type",
        "a_bare_tuple",
    ),
]
