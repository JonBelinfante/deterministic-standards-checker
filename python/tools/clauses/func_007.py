# python-kind: library
"""The clauses of FUNC-007, one for each statement."""

__all__ = ["CLAUSES"]

FUNC_007 = "FUNC-007"
A_DEF = "a_def"
AN_ASSIGNED_LAMBDA = "an_assigned_lambda"

CLAUSES = [
    (
        FUNC_007,
        0,
        "A `def` is allowed.",
        A_DEF,
        AN_ASSIGNED_LAMBDA,
    ),
    (
        FUNC_007,
        0,
        "A lambda assigned to a name fails.",
        A_DEF,
        AN_ASSIGNED_LAMBDA,
    ),
    (
        FUNC_007,
        0,
        "An annotated lambda assigned to a name fails.",
        A_DEF,
        "an_annotated_lambda",
    ),
    (
        FUNC_007,
        0,
        "A lambda assigned in a function fails.",
        A_DEF,
        "a_lambda_in_a_function",
    ),
    (
        FUNC_007,
        0,
        "A lambda assigned in a class fails.",
        A_DEF,
        "a_lambda_in_a_class",
    ),
    (
        FUNC_007,
        0,
        "A lambda given two names fails.",
        A_DEF,
        "two_names_one_lambda",
    ),
    (
        FUNC_007,
        0,
        "A lambda as an argument is allowed.",
        "a_lambda_as_an_argument",
        AN_ASSIGNED_LAMBDA,
    ),
    (
        FUNC_007,
        0,
        "A lambda in a `return` is allowed.",
        "a_lambda_in_a_return",
        AN_ASSIGNED_LAMBDA,
    ),
    (
        FUNC_007,
        0,
        "A lambda in a list is allowed.",
        "a_lambda_in_a_list",
        AN_ASSIGNED_LAMBDA,
    ),
    (
        FUNC_007,
        0,
        "A lambda assigned to an attribute is allowed.",
        "a_lambda_assigned_to_an_attribute",
        AN_ASSIGNED_LAMBDA,
    ),
    (
        FUNC_007,
        0,
        "A lambda assigned to an item is allowed.",
        "a_lambda_assigned_to_an_item",
        AN_ASSIGNED_LAMBDA,
    ),
]
