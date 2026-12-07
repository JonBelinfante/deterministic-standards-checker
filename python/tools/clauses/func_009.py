# python-kind: library
"""The clauses of FUNC-009, one for each statement."""

__all__ = ["CLAUSES"]

FUNC_009 = "FUNC-009"
KEYWORD_ONLY_BOOLEANS = "keyword_only_booleans"
A_BOOLEAN_ANNOTATION = "a_boolean_annotation"

CLAUSES = [
    (
        FUNC_009,
        0,
        "A boolean parameter is keyword-only.",
        KEYWORD_ONLY_BOOLEANS,
        A_BOOLEAN_ANNOTATION,
    ),
    (
        FUNC_009,
        0,
        "A default of `True` is a boolean.",
        KEYWORD_ONLY_BOOLEANS,
        "a_default_of_true",
    ),
    (
        FUNC_009,
        0,
        "A default of `False` is a boolean.",
        KEYWORD_ONLY_BOOLEANS,
        "a_default_of_false",
    ),
    (
        FUNC_009,
        0,
        "A positional-only boolean fails.",
        KEYWORD_ONLY_BOOLEANS,
        "a_positional_only_boolean",
    ),
    (
        FUNC_009,
        0,
        "A method is judged.",
        KEYWORD_ONLY_BOOLEANS,
        "a_method",
    ),
    (
        FUNC_009,
        0,
        "An async function is judged.",
        KEYWORD_ONLY_BOOLEANS,
        "an_async_function",
    ),
    (
        FUNC_009,
        0,
        "Each parameter is judged.",
        KEYWORD_ONLY_BOOLEANS,
        "the_second_parameter",
    ),
    (
        FUNC_009,
        0,
        "Parameters that are not booleans are allowed.",
        "no_booleans",
        A_BOOLEAN_ANNOTATION,
    ),
    (
        FUNC_009,
        0,
        "A union that holds `bool` is not judged.",
        "a_boolean_in_a_union_is_not_judged",
        A_BOOLEAN_ANNOTATION,
    ),
    (
        FUNC_009,
        0,
        "A script is not judged.",
        "a_script_is_not_judged",
        A_BOOLEAN_ANNOTATION,
    ),
]
