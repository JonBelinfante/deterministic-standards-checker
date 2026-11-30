# python-kind: library
"""The clauses of FUNC-007, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "FUNC-007",
        0,
        "A `def` is allowed.",
        "a_def",
        "an_assigned_lambda",
    ),
    (
        "FUNC-007",
        0,
        "A lambda assigned to a name fails.",
        "a_def",
        "an_assigned_lambda",
    ),
    (
        "FUNC-007",
        0,
        "An annotated lambda assigned to a name fails.",
        "a_def",
        "an_annotated_lambda",
    ),
    (
        "FUNC-007",
        0,
        "A lambda assigned in a function fails.",
        "a_def",
        "a_lambda_in_a_function",
    ),
    (
        "FUNC-007",
        0,
        "A lambda assigned in a class fails.",
        "a_def",
        "a_lambda_in_a_class",
    ),
    (
        "FUNC-007",
        0,
        "A lambda given two names fails.",
        "a_def",
        "two_names_one_lambda",
    ),
    (
        "FUNC-007",
        0,
        "A lambda as an argument is allowed.",
        "a_lambda_as_an_argument",
        "an_assigned_lambda",
    ),
    (
        "FUNC-007",
        0,
        "A lambda in a `return` is allowed.",
        "a_lambda_in_a_return",
        "an_assigned_lambda",
    ),
    (
        "FUNC-007",
        0,
        "A lambda in a list is allowed.",
        "a_lambda_in_a_list",
        "an_assigned_lambda",
    ),
    (
        "FUNC-007",
        0,
        "A lambda assigned to an attribute is allowed.",
        "a_lambda_assigned_to_an_attribute",
        "an_assigned_lambda",
    ),
    (
        "FUNC-007",
        0,
        "A lambda assigned to an item is allowed.",
        "a_lambda_assigned_to_an_item",
        "an_assigned_lambda",
    ),
]
