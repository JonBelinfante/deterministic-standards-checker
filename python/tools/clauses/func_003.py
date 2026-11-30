# python-kind: library
"""The clauses of FUNC-003, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "FUNC-003",
        0,
        "Five parameters are allowed.",
        "five_parameters",
        "six_parameters",
    ),
    (
        "FUNC-003",
        0,
        "Six parameters fail.",
        "five_parameters",
        "six_parameters",
    ),
    (
        "FUNC-003",
        0,
        "`*args` and `**kwargs` count.",
        "five_parameters",
        "args_and_kwargs_count",
    ),
    (
        "FUNC-003",
        0,
        "Positional-only parameters count.",
        "five_parameters",
        "positional_only_parameters",
    ),
    (
        "FUNC-003",
        0,
        "A first `self` is not counted.",
        "self_is_not_counted",
        "six_with_self",
    ),
    (
        "FUNC-003",
        0,
        "A first `cls` is not counted.",
        "cls_is_not_counted",
        "six_parameters",
    ),
    (
        "FUNC-003",
        0,
        "Keyword-only parameters are not counted.",
        "more_keyword_only_parameters",
        "six_parameters",
    ),
    (
        "FUNC-003",
        0,
        "An async function is judged.",
        "five_parameters",
        "an_async_function",
    ),
    (
        "FUNC-003",
        0,
        "A function with no parameters is allowed.",
        "no_parameters",
        "six_parameters",
    ),
]
