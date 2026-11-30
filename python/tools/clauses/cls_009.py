# python-kind: library
"""The clauses of CLS-009, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "CLS-009",
        0,
        "An abstract method is allowed.",
        "abstract_methods",
        "a_bare_name",
    ),
    (
        "CLS-009",
        0,
        "A bare `raise NotImplementedError` fails.",
        "abstract_methods",
        "a_bare_name",
    ),
    (
        "CLS-009",
        0,
        "A `NotImplementedError` with a message fails.",
        "abstract_methods",
        "with_a_message",
    ),
    (
        "CLS-009",
        0,
        "A function that raises it fails.",
        "abstract_methods",
        "in_a_function",
    ),
    (
        "CLS-009",
        0,
        "A branch that raises it fails.",
        "abstract_methods",
        "in_a_branch",
    ),
    (
        "CLS-009",
        0,
        "A dotted name fails.",
        "abstract_methods",
        "a_dotted_name",
    ),
    (
        "CLS-009",
        0,
        "Another error is allowed.",
        "other_errors",
        "a_bare_name",
    ),
    (
        "CLS-009",
        0,
        "A protocol is allowed.",
        "a_protocol",
        "a_bare_name",
    ),
    (
        "CLS-009",
        0,
        "Returning `NotImplemented` is allowed.",
        "returning_not_implemented",
        "a_bare_name",
    ),
    (
        "CLS-009",
        0,
        "A bare `raise` is allowed.",
        "a_bare_raise",
        "a_bare_name",
    ),
]
