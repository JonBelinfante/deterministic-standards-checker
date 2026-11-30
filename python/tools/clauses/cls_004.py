# python-kind: library
"""The clauses of CLS-004, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "CLS-004",
        0,
        "`super()` takes no argument.",
        "zero_argument_super",
        "super_with_two_arguments",
    ),
    (
        "CLS-004",
        0,
        "`super(Class)` fails.",
        "zero_argument_super",
        "super_with_one_argument",
    ),
    (
        "CLS-004",
        0,
        "The name `super` alone is not a call.",
        "super_as_a_name",
        "super_with_two_arguments",
    ),
]
