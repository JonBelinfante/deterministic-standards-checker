# python-kind: library
"""The clauses of CLS-001, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "CLS-001",
        0,
        "A class of 15 methods is allowed.",
        "fifteen_methods",
        "sixteen_methods",
    ),
    (
        "CLS-001",
        0,
        "A class of 16 methods fails.",
        "fifteen_methods",
        "sixteen_methods",
    ),
    (
        "CLS-001",
        0,
        "A class of 10 public attributes is allowed.",
        "ten_public_attributes",
        "eleven_public_attributes",
    ),
    (
        "CLS-001",
        0,
        "A class of 11 public attributes fails.",
        "ten_public_attributes",
        "eleven_public_attributes",
    ),
    (
        "CLS-001",
        0,
        "Attributes that `__init__` sets count.",
        "ten_public_attributes",
        "attributes_set_on_self",
    ),
    (
        "CLS-001",
        0,
        "Async methods count.",
        "fifteen_methods",
        "async_methods_count",
    ),
    (
        "CLS-001",
        0,
        "Annotated attributes count.",
        "ten_public_attributes",
        "annotated_attributes_count",
    ),
    (
        "CLS-001",
        0,
        "Private attributes are not counted.",
        "private_attributes_are_not_counted",
        "eleven_public_attributes",
    ),
    (
        "CLS-001",
        0,
        "A nested class is counted on its own.",
        "a_nested_class_is_counted_on_its_own",
        "sixteen_methods",
    ),
    (
        "CLS-001",
        0,
        "Both limits are reported.",
        "fifteen_methods",
        "both_faults",
    ),
]
