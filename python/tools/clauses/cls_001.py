# python-kind: library
"""The clauses of CLS-001, one for each statement."""

__all__ = ["CLAUSES"]

CLS_001 = "CLS-001"
FIFTEEN_METHODS = "fifteen_methods"
SIXTEEN_METHODS = "sixteen_methods"
TEN_PUBLIC_ATTRIBUTES = "ten_public_attributes"
ELEVEN_PUBLIC_ATTRIBUTES = "eleven_public_attributes"

CLAUSES = [
    (
        CLS_001,
        0,
        "A class of 15 methods is allowed.",
        FIFTEEN_METHODS,
        SIXTEEN_METHODS,
    ),
    (
        CLS_001,
        0,
        "A class of 16 methods fails.",
        FIFTEEN_METHODS,
        SIXTEEN_METHODS,
    ),
    (
        CLS_001,
        0,
        "A class of 10 public attributes is allowed.",
        TEN_PUBLIC_ATTRIBUTES,
        ELEVEN_PUBLIC_ATTRIBUTES,
    ),
    (
        CLS_001,
        0,
        "A class of 11 public attributes fails.",
        TEN_PUBLIC_ATTRIBUTES,
        ELEVEN_PUBLIC_ATTRIBUTES,
    ),
    (
        CLS_001,
        0,
        "Attributes that `__init__` sets count.",
        TEN_PUBLIC_ATTRIBUTES,
        "attributes_set_on_self",
    ),
    (
        CLS_001,
        0,
        "Async methods count.",
        FIFTEEN_METHODS,
        "async_methods_count",
    ),
    (
        CLS_001,
        0,
        "Annotated attributes count.",
        TEN_PUBLIC_ATTRIBUTES,
        "annotated_attributes_count",
    ),
    (
        CLS_001,
        0,
        "Private attributes are not counted.",
        "private_attributes_are_not_counted",
        ELEVEN_PUBLIC_ATTRIBUTES,
    ),
    (
        CLS_001,
        0,
        "A nested class is counted on its own.",
        "a_nested_class_is_counted_on_its_own",
        SIXTEEN_METHODS,
    ),
    (
        CLS_001,
        0,
        "Both limits are reported.",
        FIFTEEN_METHODS,
        "both_faults",
    ),
]
