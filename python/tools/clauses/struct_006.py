# python-kind: library
"""The clauses of STRUCT-006, one for each statement."""

__all__ = ["CLAUSES"]

STRUCT_006 = "STRUCT-006"
ALL_LIST = "all_list"
NO_ALL = "no_all"

CLAUSES = [
    (
        STRUCT_006,
        0,
        "A library declares `__all__` as a list.",
        ALL_LIST,
        NO_ALL,
    ),
    (
        STRUCT_006,
        0,
        "`__all__` may be a tuple.",
        "all_tuple",
        "all_is_a_call",
    ),
    (
        STRUCT_006,
        0,
        "`__all__` is not a call.",
        ALL_LIST,
        "all_is_a_call",
    ),
    (
        STRUCT_006,
        0,
        "`__all__` is not a set.",
        ALL_LIST,
        "all_is_a_set",
    ),
    (
        STRUCT_006,
        0,
        "`__all__` is not a comprehension.",
        ALL_LIST,
        "all_is_a_comprehension",
    ),
    (
        STRUCT_006,
        0,
        "`__all__` is not a sum of lists.",
        ALL_LIST,
        "all_is_a_sum",
    ),
    (
        STRUCT_006,
        0,
        "Each entry is a string, not a name.",
        ALL_LIST,
        "an_entry_is_a_name",
    ),
    (
        STRUCT_006,
        0,
        "Each entry is a string, not a number.",
        ALL_LIST,
        "an_entry_is_a_number",
    ),
    (
        STRUCT_006,
        0,
        "Each entry names a definition of the file.",
        "every_kind_of_definition",
        "an_entry_is_not_defined",
    ),
    (
        STRUCT_006,
        0,
        "An imported name is not a definition of the file.",
        ALL_LIST,
        "an_entry_is_an_import",
    ),
    (
        STRUCT_006,
        0,
        "`__all__` may be added to, and each part is judged.",
        "all_extended",
        "a_later_entry_is_not_defined",
    ),
    (
        STRUCT_006,
        0,
        "Every assignment to `__all__` is judged, in order.",
        "all_extended",
        "every_assignment_is_judged",
    ),
    (
        STRUCT_006,
        0,
        "An empty `__all__` is allowed.",
        "an_empty_all",
        NO_ALL,
    ),
    (
        STRUCT_006,
        0,
        "A script is not judged by this rule.",
        "a_script_is_not_judged",
        NO_ALL,
    ),
    (
        STRUCT_006,
        0,
        "A test is not judged by this rule.",
        "a_test_is_not_judged",
        NO_ALL,
    ),
]
