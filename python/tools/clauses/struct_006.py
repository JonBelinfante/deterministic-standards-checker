# python-kind: library
"""The clauses of STRUCT-006, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "STRUCT-006",
        0,
        "A library declares `__all__` as a list.",
        "all_list",
        "no_all",
    ),
    (
        "STRUCT-006",
        0,
        "`__all__` may be a tuple.",
        "all_tuple",
        "all_is_a_call",
    ),
    (
        "STRUCT-006",
        0,
        "`__all__` is not a call.",
        "all_list",
        "all_is_a_call",
    ),
    (
        "STRUCT-006",
        0,
        "`__all__` is not a set.",
        "all_list",
        "all_is_a_set",
    ),
    (
        "STRUCT-006",
        0,
        "`__all__` is not a comprehension.",
        "all_list",
        "all_is_a_comprehension",
    ),
    (
        "STRUCT-006",
        0,
        "`__all__` is not a sum of lists.",
        "all_list",
        "all_is_a_sum",
    ),
    (
        "STRUCT-006",
        0,
        "Each entry is a string, not a name.",
        "all_list",
        "an_entry_is_a_name",
    ),
    (
        "STRUCT-006",
        0,
        "Each entry is a string, not a number.",
        "all_list",
        "an_entry_is_a_number",
    ),
    (
        "STRUCT-006",
        0,
        "Each entry names a definition of the file.",
        "every_kind_of_definition",
        "an_entry_is_not_defined",
    ),
    (
        "STRUCT-006",
        0,
        "An imported name is not a definition of the file.",
        "all_list",
        "an_entry_is_an_import",
    ),
    (
        "STRUCT-006",
        0,
        "`__all__` may be added to, and each part is judged.",
        "all_extended",
        "a_later_entry_is_not_defined",
    ),
    (
        "STRUCT-006",
        0,
        "Every assignment to `__all__` is judged, in order.",
        "all_extended",
        "every_assignment_is_judged",
    ),
    (
        "STRUCT-006",
        0,
        "An empty `__all__` is allowed.",
        "an_empty_all",
        "no_all",
    ),
    (
        "STRUCT-006",
        0,
        "A script is not judged by this rule.",
        "a_script_is_not_judged",
        "no_all",
    ),
    (
        "STRUCT-006",
        0,
        "A test is not judged by this rule.",
        "a_test_is_not_judged",
        "no_all",
    ),
]
