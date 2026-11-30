# python-kind: library
"""The clauses of CLS-009, one for each statement."""

__all__ = ["CLAUSES"]

CLS_009 = "CLS-009"
ABSTRACT_METHODS = "abstract_methods"
A_BARE_NAME = "a_bare_name"

CLAUSES = [
    (
        CLS_009,
        0,
        "An abstract method is allowed.",
        ABSTRACT_METHODS,
        A_BARE_NAME,
    ),
    (
        CLS_009,
        0,
        "A bare `raise NotImplementedError` fails.",
        ABSTRACT_METHODS,
        A_BARE_NAME,
    ),
    (
        CLS_009,
        0,
        "A `NotImplementedError` with a message fails.",
        ABSTRACT_METHODS,
        "with_a_message",
    ),
    (
        CLS_009,
        0,
        "A function that raises it fails.",
        ABSTRACT_METHODS,
        "in_a_function",
    ),
    (
        CLS_009,
        0,
        "A branch that raises it fails.",
        ABSTRACT_METHODS,
        "in_a_branch",
    ),
    (
        CLS_009,
        0,
        "A dotted name fails.",
        ABSTRACT_METHODS,
        "a_dotted_name",
    ),
    (
        CLS_009,
        0,
        "Another error is allowed.",
        "other_errors",
        A_BARE_NAME,
    ),
    (
        CLS_009,
        0,
        "A protocol is allowed.",
        "a_protocol",
        A_BARE_NAME,
    ),
    (
        CLS_009,
        0,
        "Returning `NotImplemented` is allowed.",
        "returning_not_implemented",
        A_BARE_NAME,
    ),
    (
        CLS_009,
        0,
        "A bare `raise` is allowed.",
        "a_bare_raise",
        A_BARE_NAME,
    ),
]
