# python-kind: library
"""The clauses of FUNC-005, one for each statement."""

__all__ = ["CLAUSES"]

FUNC_005 = "FUNC-005"
IMMUTABLE_DEFAULTS = "immutable_defaults"
A_LIST = "a_list"

CLAUSES = [
    (
        FUNC_005,
        0,
        "An immutable default is allowed.",
        IMMUTABLE_DEFAULTS,
        A_LIST,
    ),
    (
        FUNC_005,
        0,
        "A list default fails.",
        IMMUTABLE_DEFAULTS,
        A_LIST,
    ),
    (
        FUNC_005,
        0,
        "A dict default fails.",
        IMMUTABLE_DEFAULTS,
        "a_dict",
    ),
    (
        FUNC_005,
        0,
        "A set display default fails.",
        IMMUTABLE_DEFAULTS,
        "a_set_display",
    ),
    (
        FUNC_005,
        0,
        "A `set()` default fails.",
        IMMUTABLE_DEFAULTS,
        "a_set_call",
    ),
    (
        FUNC_005,
        0,
        "A `dict()` default fails.",
        IMMUTABLE_DEFAULTS,
        "a_dict_call",
    ),
    (
        FUNC_005,
        0,
        "A call as a default fails.",
        IMMUTABLE_DEFAULTS,
        "a_call",
    ),
    (
        FUNC_005,
        0,
        "A list comprehension default fails.",
        IMMUTABLE_DEFAULTS,
        "a_list_comprehension",
    ),
    (
        FUNC_005,
        0,
        "A dict comprehension default fails.",
        IMMUTABLE_DEFAULTS,
        "a_dict_comprehension",
    ),
    (
        FUNC_005,
        0,
        "A keyword-only default is judged.",
        IMMUTABLE_DEFAULTS,
        "a_keyword_only_default",
    ),
    (
        FUNC_005,
        0,
        "A method default is judged.",
        IMMUTABLE_DEFAULTS,
        "a_method",
    ),
    (
        FUNC_005,
        0,
        "An async function default is judged.",
        IMMUTABLE_DEFAULTS,
        "an_async_function",
    ),
    (
        FUNC_005,
        0,
        "A nested list default fails.",
        IMMUTABLE_DEFAULTS,
        "a_nested_list",
    ),
    (
        FUNC_005,
        0,
        "A name as a default is allowed.",
        "a_name_as_a_default",
        A_LIST,
    ),
    (
        FUNC_005,
        0,
        "A function with no default is allowed.",
        "no_defaults",
        A_LIST,
    ),
]
