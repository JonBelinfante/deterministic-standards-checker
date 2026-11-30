# python-kind: library
"""The clauses of IDIOM-015, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "IDIOM-015",
        0,
        "A `!s` conversion is allowed.",
        "a_conversion",
        "str_in_a_field",
    ),
    (
        "IDIOM-015",
        0,
        "A `!r` conversion is allowed.",
        "a_repr_conversion",
        "repr_in_a_field",
    ),
    (
        "IDIOM-015",
        0,
        "A plain field is allowed.",
        "a_plain_field",
        "str_in_a_field",
    ),
    (
        "IDIOM-015",
        0,
        "`str()` outside a field is allowed.",
        "str_outside_a_field",
        "str_in_a_field",
    ),
    (
        "IDIOM-015",
        0,
        "Another call in a field is allowed.",
        "another_call_in_a_field",
        "str_in_a_field",
    ),
    (
        "IDIOM-015",
        0,
        "`str()` in a field fails.",
        "a_conversion",
        "str_in_a_field",
    ),
    (
        "IDIOM-015",
        0,
        "`repr()` in a field fails.",
        "a_conversion",
        "repr_in_a_field",
    ),
    (
        "IDIOM-015",
        0,
        "`str()` in a field with text around it fails.",
        "a_conversion",
        "str_with_text_around",
    ),
    (
        "IDIOM-015",
        0,
        "Each field is judged.",
        "a_conversion",
        "two_fields",
    ),
]
