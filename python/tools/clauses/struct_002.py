# python-kind: library
"""The clauses of STRUCT-002, one for each statement."""

__all__ = ["CLAUSES"]

STRUCT_002 = "STRUCT-002"

CLAUSES = [
    (
        STRUCT_002,
        0,
        "A type-parameter default on a function fails.",
        "plain",
        "default_on_a_function",
    ),
    (
        STRUCT_002,
        0,
        "A type-parameter default on a class fails.",
        "no_default_on_a_class",
        "default_on_a_class",
    ),
    (
        STRUCT_002,
        0,
        "A type-parameter default on a type alias fails.",
        "alias",
        "default_on_an_alias",
    ),
    (
        STRUCT_002,
        0,
        "A template string fails.",
        "strings",
        "template_string",
    ),
    (
        STRUCT_002,
        0,
        "A raw template string fails.",
        "strings",
        "raw_template_string",
    ),
    (
        STRUCT_002,
        0,
        "An except clause with two classes and no brackets fails.",
        "except_with_brackets",
        "except_without_brackets",
    ),
    (
        STRUCT_002,
        0,
        "Each form is reported, in the order of the file.",
        "plain",
        "all_three_forms",
    ),
    (
        STRUCT_002,
        0,
        (
            "Bytes that are not text are judged by LAY-001 and not "
            "here."
        ),
        "not_text",
        "default_on_a_function",
    ),
]
