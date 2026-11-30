# python-kind: library
"""The clauses of IMP-008, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "IMP-008",
        0,
        "A name used in annotations is allowed.",
        "used_in_annotations",
        "used_in_a_call",
    ),
    (
        "IMP-008",
        0,
        "A name used in a string annotation is allowed.",
        "used_in_a_string_annotation",
        "used_in_a_call",
    ),
    (
        "IMP-008",
        0,
        "A name used in a variable annotation is allowed.",
        "used_in_a_variable_annotation",
        "used_in_a_call",
    ),
    (
        "IMP-008",
        0,
        "A name used inside a larger annotation is allowed.",
        "used_in_a_nested_annotation",
        "used_in_a_call",
    ),
    (
        "IMP-008",
        0,
        "A name that is not used is allowed.",
        "not_used_at_all",
        "used_in_a_call",
    ),
    (
        "IMP-008",
        0,
        "A name used in a call fails.",
        "used_in_annotations",
        "used_in_a_call",
    ),
    (
        "IMP-008",
        0,
        "A name used as a base class fails.",
        "used_in_annotations",
        "used_as_a_base_class",
    ),
    (
        "IMP-008",
        0,
        "A name used as a default fails.",
        "used_in_annotations",
        "used_as_a_default",
    ),
    (
        "IMP-008",
        0,
        "A name used in a decorator fails.",
        "used_in_annotations",
        "used_in_a_decorator",
    ),
    (
        "IMP-008",
        0,
        "A name imported with `from` and called fails.",
        "used_in_annotations",
        "a_from_import_that_is_called",
    ),
    (
        "IMP-008",
        0,
        "An alias that is used fails.",
        "used_in_annotations",
        "an_alias_that_is_used",
    ),
    (
        "IMP-008",
        0,
        "A name used in `isinstance` fails.",
        "used_in_annotations",
        "used_in_an_isinstance",
    ),
    (
        "IMP-008",
        0,
        "Every use is reported.",
        "used_in_annotations",
        "every_use_is_reported",
    ),
    (
        "IMP-008",
        0,
        "An import outside the block is not judged.",
        "an_import_outside_the_block_may_be_used_anywhere",
        "used_in_a_call",
    ),
]
