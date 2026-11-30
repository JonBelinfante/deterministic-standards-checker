# python-kind: library
"""The clauses of TYPE-006, one for each statement."""

__all__ = ["CLAUSES"]

TYPE_006 = "TYPE-006"
A_FORWARD_REFERENCE = "a_forward_reference"
A_NAME_DEFINED_EARLIER = "a_name_defined_earlier"

CLAUSES = [
    (
        TYPE_006,
        0,
        "A name defined later may be written as a string.",
        A_FORWARD_REFERENCE,
        A_NAME_DEFINED_EARLIER,
    ),
    (
        TYPE_006,
        0,
        "A name defined earlier may not.",
        A_FORWARD_REFERENCE,
        A_NAME_DEFINED_EARLIER,
    ),
    (
        TYPE_006,
        0,
        "An imported name may not.",
        A_FORWARD_REFERENCE,
        "an_imported_name",
    ),
    (
        TYPE_006,
        0,
        "A name that is not defined may not.",
        A_FORWARD_REFERENCE,
        "a_name_that_is_not_defined",
    ),
    (
        TYPE_006,
        0,
        "A string that is not a type may not.",
        A_FORWARD_REFERENCE,
        "a_string_that_is_not_a_type",
    ),
    (
        TYPE_006,
        0,
        "An empty string may not.",
        A_FORWARD_REFERENCE,
        "an_empty_string",
    ),
    (
        TYPE_006,
        0,
        "A string inside a generic is judged.",
        "a_forward_reference_in_a_generic",
        "a_string_inside_a_generic",
    ),
    (
        TYPE_006,
        0,
        "Every name in the string must be defined later.",
        A_FORWARD_REFERENCE,
        "a_later_name_and_an_unknown_one",
    ),
    (
        TYPE_006,
        0,
        "A variable annotation is judged.",
        A_FORWARD_REFERENCE,
        "a_variable_annotation",
    ),
    (
        TYPE_006,
        0,
        "A `Literal` string is a value.",
        "literal_strings_are_values",
        A_NAME_DEFINED_EARLIER,
    ),
    (
        TYPE_006,
        0,
        "An `Annotated` note is a value.",
        "annotated_metadata",
        A_NAME_DEFINED_EARLIER,
    ),
    (
        TYPE_006,
        0,
        "A name defined later by a `type` statement is allowed.",
        "a_forward_reference_to_a_later_alias",
        A_NAME_DEFINED_EARLIER,
    ),
    (
        TYPE_006,
        0,
        "A file with no string annotation has nothing to judge.",
        "no_strings",
        A_NAME_DEFINED_EARLIER,
    ),
]
