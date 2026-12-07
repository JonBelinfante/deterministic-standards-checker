# python-kind: library
"""The clauses of IMP-004, one for each statement."""

__all__ = ["CLAUSES"]

IMP_004 = "IMP-004"
TWO_GROUPS = "two_groups"
UNSORTED_STANDARD_LIBRARY = "unsorted_standard_library"

CLAUSES = [
    (
        IMP_004,
        0,
        "The standard library comes first.",
        TWO_GROUPS,
        "a_standard_import_after_another_import",
    ),
    (
        IMP_004,
        0,
        "A group is sorted by module path.",
        TWO_GROUPS,
        UNSORTED_STANDARD_LIBRARY,
    ),
    (
        IMP_004,
        0,
        "The other group is sorted by module path.",
        TWO_GROUPS,
        "unsorted_other_modules",
    ),
    (
        IMP_004,
        0,
        "Case is ignored in the order.",
        "sorted_ignoring_case",
        "case_decides_nothing",
    ),
    (
        IMP_004,
        0,
        "The groups have one blank line between them.",
        TWO_GROUPS,
        "no_blank_line_between_groups",
    ),
    (
        IMP_004,
        0,
        "The groups do not have two blank lines between them.",
        TWO_GROUPS,
        "two_blank_lines_between_groups",
    ),
    (
        IMP_004,
        0,
        "A group has no blank line inside it.",
        "only_the_standard_library",
        "a_blank_line_inside_a_group",
    ),
    (
        IMP_004,
        0,
        "A `from` import is sorted by its module.",
        "from_and_import_sorted_together",
        "a_from_import_out_of_order",
    ),
    (
        IMP_004,
        0,
        "A package comes before its submodule.",
        "a_submodule_after_its_package",
        "a_submodule_before_its_package",
    ),
    (
        IMP_004,
        0,
        "There are two groups and no third.",
        TWO_GROUPS,
        "a_third_group",
    ),
    (
        IMP_004,
        0,
        "A comment between imports is not a blank line.",
        "a_comment_between_imports",
        "a_blank_line_inside_a_group",
    ),
    (
        IMP_004,
        0,
        "A `__future__` import is apart from the groups.",
        "the_future_import_is_apart",
        "a_standard_import_after_another_import",
    ),
    (
        IMP_004,
        0,
        "A file of only the standard library is one group.",
        "only_the_standard_library",
        UNSORTED_STANDARD_LIBRARY,
    ),
    (
        IMP_004,
        0,
        "A file of only other modules is one group.",
        "only_other_modules",
        "unsorted_other_modules",
    ),
    (
        IMP_004,
        0,
        "One import has nothing to be sorted with.",
        "one_import",
        UNSORTED_STANDARD_LIBRARY,
    ),
    (
        IMP_004,
        0,
        "Each fault is reported.",
        TWO_GROUPS,
        "every_fault_is_reported",
    ),
]
