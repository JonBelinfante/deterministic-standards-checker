# python-kind: library
"""The clauses of IDIOM-016, one for each statement."""

__all__ = ["CLAUSES"]

IDIOM_016 = "IDIOM-016"
BRACES = "braces"
DICT_WITH_NO_ARGUMENT = "dict_with_no_argument"
LIST_WITH_NO_ARGUMENT = "list_with_no_argument"

CLAUSES = [
    (
        IDIOM_016,
        0,
        "`{}` is allowed.",
        BRACES,
        DICT_WITH_NO_ARGUMENT,
    ),
    (
        IDIOM_016,
        0,
        "A call with an argument is allowed.",
        "a_call_with_an_argument",
        LIST_WITH_NO_ARGUMENT,
    ),
    (
        IDIOM_016,
        0,
        "`dict` with keywords is allowed.",
        "dict_with_keywords",
        DICT_WITH_NO_ARGUMENT,
    ),
    (
        IDIOM_016,
        0,
        "A call of another name is allowed.",
        "another_name",
        DICT_WITH_NO_ARGUMENT,
    ),
    (
        IDIOM_016,
        0,
        "A method called `list` is allowed.",
        "a_method_called_list",
        LIST_WITH_NO_ARGUMENT,
    ),
    (
        IDIOM_016,
        0,
        "`dict()` fails.",
        BRACES,
        DICT_WITH_NO_ARGUMENT,
    ),
    (
        IDIOM_016,
        0,
        "`list()` fails.",
        BRACES,
        LIST_WITH_NO_ARGUMENT,
    ),
    (
        IDIOM_016,
        0,
        "`tuple()` fails.",
        BRACES,
        "tuple_with_no_argument",
    ),
    (
        IDIOM_016,
        0,
        "A call in a default value fails.",
        BRACES,
        "in_a_default",
    ),
]
