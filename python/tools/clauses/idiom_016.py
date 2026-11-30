# python-kind: library
"""The clauses of IDIOM-016, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "IDIOM-016",
        0,
        "`{}` is allowed.",
        "braces",
        "dict_with_no_argument",
    ),
    (
        "IDIOM-016",
        0,
        "A call with an argument is allowed.",
        "a_call_with_an_argument",
        "list_with_no_argument",
    ),
    (
        "IDIOM-016",
        0,
        "`dict` with keywords is allowed.",
        "dict_with_keywords",
        "dict_with_no_argument",
    ),
    (
        "IDIOM-016",
        0,
        "A call of another name is allowed.",
        "another_name",
        "dict_with_no_argument",
    ),
    (
        "IDIOM-016",
        0,
        "A method called `list` is allowed.",
        "a_method_called_list",
        "list_with_no_argument",
    ),
    (
        "IDIOM-016",
        0,
        "`dict()` fails.",
        "braces",
        "dict_with_no_argument",
    ),
    (
        "IDIOM-016",
        0,
        "`list()` fails.",
        "braces",
        "list_with_no_argument",
    ),
    (
        "IDIOM-016",
        0,
        "`tuple()` fails.",
        "braces",
        "tuple_with_no_argument",
    ),
    (
        "IDIOM-016",
        0,
        "A call in a default value fails.",
        "braces",
        "in_a_default",
    ),
]
