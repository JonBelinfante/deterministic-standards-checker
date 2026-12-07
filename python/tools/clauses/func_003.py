# python-kind: library
"""The clauses of FUNC-003, one for each statement."""

__all__ = ["CLAUSES"]

FUNC_003 = "FUNC-003"
FIVE_PARAMETERS = "five_parameters"
SIX_PARAMETERS = "six_parameters"

CLAUSES = [
    (
        FUNC_003,
        0,
        "Five parameters are allowed.",
        FIVE_PARAMETERS,
        SIX_PARAMETERS,
    ),
    (
        FUNC_003,
        0,
        "Six parameters fail.",
        FIVE_PARAMETERS,
        SIX_PARAMETERS,
    ),
    (
        FUNC_003,
        0,
        "`*args` and `**kwargs` count.",
        FIVE_PARAMETERS,
        "args_and_kwargs_count",
    ),
    (
        FUNC_003,
        0,
        "Positional-only parameters count.",
        FIVE_PARAMETERS,
        "positional_only_parameters",
    ),
    (
        FUNC_003,
        0,
        "A first `self` is not counted.",
        "self_is_not_counted",
        "six_with_self",
    ),
    (
        FUNC_003,
        0,
        "A first `cls` is not counted.",
        "cls_is_not_counted",
        SIX_PARAMETERS,
    ),
    (
        FUNC_003,
        0,
        "Keyword-only parameters are not counted.",
        "more_keyword_only_parameters",
        SIX_PARAMETERS,
    ),
    (
        FUNC_003,
        0,
        "An async function is judged.",
        FIVE_PARAMETERS,
        "an_async_function",
    ),
    (
        FUNC_003,
        0,
        "A function with no parameters is allowed.",
        "no_parameters",
        SIX_PARAMETERS,
    ),
]
