# python-kind: library
"""The clauses of FUNC-005, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "FUNC-005",
        0,
        "An immutable default is allowed.",
        "immutable_defaults",
        "a_list",
    ),
    (
        "FUNC-005",
        0,
        "A list default fails.",
        "immutable_defaults",
        "a_list",
    ),
    (
        "FUNC-005",
        0,
        "A dict default fails.",
        "immutable_defaults",
        "a_dict",
    ),
    (
        "FUNC-005",
        0,
        "A set display default fails.",
        "immutable_defaults",
        "a_set_display",
    ),
    (
        "FUNC-005",
        0,
        "A `set()` default fails.",
        "immutable_defaults",
        "a_set_call",
    ),
    (
        "FUNC-005",
        0,
        "A `dict()` default fails.",
        "immutable_defaults",
        "a_dict_call",
    ),
    (
        "FUNC-005",
        0,
        "A call as a default fails.",
        "immutable_defaults",
        "a_call",
    ),
    (
        "FUNC-005",
        0,
        "A list comprehension default fails.",
        "immutable_defaults",
        "a_list_comprehension",
    ),
    (
        "FUNC-005",
        0,
        "A dict comprehension default fails.",
        "immutable_defaults",
        "a_dict_comprehension",
    ),
    (
        "FUNC-005",
        0,
        "A keyword-only default is judged.",
        "immutable_defaults",
        "a_keyword_only_default",
    ),
    (
        "FUNC-005",
        0,
        "A method default is judged.",
        "immutable_defaults",
        "a_method",
    ),
    (
        "FUNC-005",
        0,
        "An async function default is judged.",
        "immutable_defaults",
        "an_async_function",
    ),
    (
        "FUNC-005",
        0,
        "A nested list default fails.",
        "immutable_defaults",
        "a_nested_list",
    ),
    (
        "FUNC-005",
        0,
        "A name as a default is allowed.",
        "a_name_as_a_default",
        "a_list",
    ),
    (
        "FUNC-005",
        0,
        "A function with no default is allowed.",
        "no_defaults",
        "a_list",
    ),
]
