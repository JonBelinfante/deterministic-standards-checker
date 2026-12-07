# python-kind: library
"""The clauses of TYPE-009, one for each statement."""

__all__ = ["CLAUSES"]

TYPE_009 = "TYPE-009"
PARAMETERISED = "parameterised"
BARE_SEQUENCE = "a_bare_sequence"

CLAUSES = [
    (
        TYPE_009,
        0,
        "A generic type has its parameters.",
        PARAMETERISED,
        "a_bare_list",
    ),
    (
        TYPE_009,
        0,
        "A bare `dict` fails.",
        PARAMETERISED,
        "a_bare_dict",
    ),
    (
        TYPE_009,
        0,
        "A bare `set` fails.",
        PARAMETERISED,
        "a_bare_set",
    ),
    (
        TYPE_009,
        0,
        "A bare `frozenset` fails.",
        PARAMETERISED,
        "a_bare_frozenset",
    ),
    (
        TYPE_009,
        0,
        "A bare `tuple` fails.",
        PARAMETERISED,
        "a_bare_tuple",
    ),
    (
        TYPE_009,
        0,
        "A bare `type` fails.",
        PARAMETERISED,
        "a_bare_type",
    ),
    (
        TYPE_009,
        0,
        "A bare `Sequence` fails.",
        PARAMETERISED,
        BARE_SEQUENCE,
    ),
    (
        TYPE_009,
        0,
        "A bare `Callable` fails.",
        PARAMETERISED,
        "a_bare_callable",
    ),
    (
        TYPE_009,
        0,
        "A dotted bare generic fails.",
        PARAMETERISED,
        "a_dotted_bare_generic",
    ),
    (
        TYPE_009,
        0,
        "A bare return annotation fails.",
        PARAMETERISED,
        "a_bare_return",
    ),
    (
        TYPE_009,
        0,
        "A bare variable annotation fails.",
        PARAMETERISED,
        "a_bare_variable_annotation",
    ),
    (
        TYPE_009,
        0,
        "A bare generic inside a generic fails.",
        PARAMETERISED,
        "a_bare_generic_inside_a_generic",
    ),
    (
        TYPE_009,
        0,
        "A bare member of a union fails.",
        PARAMETERISED,
        "a_bare_member_of_a_union",
    ),
    (
        TYPE_009,
        0,
        "A bare name in code is not an annotation.",
        "bare_names_in_code",
        "a_bare_list",
    ),
    (
        TYPE_009,
        0,
        "`tuple[()]` has its parameters.",
        "an_empty_tuple_type",
        "a_bare_tuple",
    ),
    (
        TYPE_009,
        0,
        "A class imported from another module is not a generic.",
        "an_imported_class_that_shares_a_name",
        BARE_SEQUENCE,
    ),
    (
        TYPE_009,
        0,
        "A class that the file declares is not a generic.",
        "a_declared_class_that_shares_a_name",
        BARE_SEQUENCE,
    ),
]
