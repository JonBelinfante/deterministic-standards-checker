# python-kind: library
"""The clauses of IMP-008, one for each statement."""

__all__ = ["CLAUSES"]

IMP_008 = "IMP-008"
USED_IN_ANNOTATIONS = "used_in_annotations"
USED_IN_A_CALL = "used_in_a_call"

CLAUSES = [
    (
        IMP_008,
        0,
        "A name used in annotations is allowed.",
        USED_IN_ANNOTATIONS,
        USED_IN_A_CALL,
    ),
    (
        IMP_008,
        0,
        "A name used in a string annotation is allowed.",
        "used_in_a_string_annotation",
        USED_IN_A_CALL,
    ),
    (
        IMP_008,
        0,
        "A name used in a variable annotation is allowed.",
        "used_in_a_variable_annotation",
        USED_IN_A_CALL,
    ),
    (
        IMP_008,
        0,
        "A name used inside a larger annotation is allowed.",
        "used_in_a_nested_annotation",
        USED_IN_A_CALL,
    ),
    (
        IMP_008,
        0,
        "A name that is not used is allowed.",
        "not_used_at_all",
        USED_IN_A_CALL,
    ),
    (
        IMP_008,
        0,
        "A name used in a call fails.",
        USED_IN_ANNOTATIONS,
        USED_IN_A_CALL,
    ),
    (
        IMP_008,
        0,
        "A name used as a base class fails.",
        USED_IN_ANNOTATIONS,
        "used_as_a_base_class",
    ),
    (
        IMP_008,
        0,
        "A name used as a default fails.",
        USED_IN_ANNOTATIONS,
        "used_as_a_default",
    ),
    (
        IMP_008,
        0,
        "A name used in a decorator fails.",
        USED_IN_ANNOTATIONS,
        "used_in_a_decorator",
    ),
    (
        IMP_008,
        0,
        "A name imported with `from` and called fails.",
        USED_IN_ANNOTATIONS,
        "a_from_import_that_is_called",
    ),
    (
        IMP_008,
        0,
        "An alias that is used fails.",
        USED_IN_ANNOTATIONS,
        "an_alias_that_is_used",
    ),
    (
        IMP_008,
        0,
        "A name used in `isinstance` fails.",
        USED_IN_ANNOTATIONS,
        "used_in_an_isinstance",
    ),
    (
        IMP_008,
        0,
        "Every use is reported.",
        USED_IN_ANNOTATIONS,
        "every_use_is_reported",
    ),
    (
        IMP_008,
        0,
        "An import outside the block is not judged.",
        "an_import_outside_the_block_may_be_used_anywhere",
        USED_IN_A_CALL,
    ),
]
