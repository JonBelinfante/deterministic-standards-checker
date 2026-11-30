# python-kind: library
"""The clauses of TYPE-006, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "TYPE-006",
        0,
        "A name defined later may be written as a string.",
        "a_forward_reference",
        "a_name_defined_earlier",
    ),
    (
        "TYPE-006",
        0,
        "A name defined earlier may not.",
        "a_forward_reference",
        "a_name_defined_earlier",
    ),
    (
        "TYPE-006",
        0,
        "An imported name may not.",
        "a_forward_reference",
        "an_imported_name",
    ),
    (
        "TYPE-006",
        0,
        "A name that is not defined may not.",
        "a_forward_reference",
        "a_name_that_is_not_defined",
    ),
    (
        "TYPE-006",
        0,
        "A string that is not a type may not.",
        "a_forward_reference",
        "a_string_that_is_not_a_type",
    ),
    (
        "TYPE-006",
        0,
        "An empty string may not.",
        "a_forward_reference",
        "an_empty_string",
    ),
    (
        "TYPE-006",
        0,
        "A string inside a generic is judged.",
        "a_forward_reference_in_a_generic",
        "a_string_inside_a_generic",
    ),
    (
        "TYPE-006",
        0,
        "Every name in the string must be defined later.",
        "a_forward_reference",
        "a_later_name_and_an_unknown_one",
    ),
    (
        "TYPE-006",
        0,
        "A variable annotation is judged.",
        "a_forward_reference",
        "a_variable_annotation",
    ),
    (
        "TYPE-006",
        0,
        "A `Literal` string is a value.",
        "literal_strings_are_values",
        "a_name_defined_earlier",
    ),
    (
        "TYPE-006",
        0,
        "An `Annotated` note is a value.",
        "annotated_metadata",
        "a_name_defined_earlier",
    ),
    (
        "TYPE-006",
        0,
        "A name defined later by a `type` statement is allowed.",
        "a_forward_reference_to_a_later_alias",
        "a_name_defined_earlier",
    ),
    (
        "TYPE-006",
        0,
        "A file with no string annotation has nothing to judge.",
        "no_strings",
        "a_name_defined_earlier",
    ),
]
