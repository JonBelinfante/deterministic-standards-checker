# python-kind: library
"""The clauses of IDIOM-015, one for each statement."""

__all__ = ["CLAUSES"]

IDIOM_015 = "IDIOM-015"
A_CONVERSION = "a_conversion"
STR_IN_A_FIELD = "str_in_a_field"

CLAUSES = [
    (
        IDIOM_015,
        0,
        "A `!s` conversion is allowed.",
        A_CONVERSION,
        STR_IN_A_FIELD,
    ),
    (
        IDIOM_015,
        0,
        "A `!r` conversion is allowed.",
        "a_repr_conversion",
        "repr_in_a_field",
    ),
    (
        IDIOM_015,
        0,
        "A plain field is allowed.",
        "a_plain_field",
        STR_IN_A_FIELD,
    ),
    (
        IDIOM_015,
        0,
        "`str()` outside a field is allowed.",
        "str_outside_a_field",
        STR_IN_A_FIELD,
    ),
    (
        IDIOM_015,
        0,
        "Another call in a field is allowed.",
        "another_call_in_a_field",
        STR_IN_A_FIELD,
    ),
    (
        IDIOM_015,
        0,
        "`str()` in a field fails.",
        A_CONVERSION,
        STR_IN_A_FIELD,
    ),
    (
        IDIOM_015,
        0,
        "`repr()` in a field fails.",
        A_CONVERSION,
        "repr_in_a_field",
    ),
    (
        IDIOM_015,
        0,
        "`str()` in a field with text around it fails.",
        A_CONVERSION,
        "str_with_text_around",
    ),
    (
        IDIOM_015,
        0,
        "Each field is judged.",
        A_CONVERSION,
        "two_fields",
    ),
]
