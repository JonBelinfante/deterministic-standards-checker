# python-kind: library
"""The clauses of FUNC-009, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "FUNC-009",
        0,
        "A boolean parameter is keyword-only.",
        "keyword_only_booleans",
        "a_boolean_annotation",
    ),
    (
        "FUNC-009",
        0,
        "A default of `True` is a boolean.",
        "keyword_only_booleans",
        "a_default_of_true",
    ),
    (
        "FUNC-009",
        0,
        "A default of `False` is a boolean.",
        "keyword_only_booleans",
        "a_default_of_false",
    ),
    (
        "FUNC-009",
        0,
        "A positional-only boolean fails.",
        "keyword_only_booleans",
        "a_positional_only_boolean",
    ),
    (
        "FUNC-009",
        0,
        "A method is judged.",
        "keyword_only_booleans",
        "a_method",
    ),
    (
        "FUNC-009",
        0,
        "An async function is judged.",
        "keyword_only_booleans",
        "an_async_function",
    ),
    (
        "FUNC-009",
        0,
        "Each parameter is judged.",
        "keyword_only_booleans",
        "the_second_parameter",
    ),
    (
        "FUNC-009",
        0,
        "Parameters that are not booleans are allowed.",
        "no_booleans",
        "a_boolean_annotation",
    ),
    (
        "FUNC-009",
        0,
        "A union that holds `bool` is not judged.",
        "a_boolean_in_a_union_is_not_judged",
        "a_boolean_annotation",
    ),
    (
        "FUNC-009",
        0,
        "A script is not judged.",
        "a_script_is_not_judged",
        "a_boolean_annotation",
    ),
]
