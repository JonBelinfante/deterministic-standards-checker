# python-kind: library
"""The clauses of STRUCT-007, one for each statement."""

__all__ = ["CLAUSES"]

STRUCT_007 = "STRUCT-007"
IN_ORDER = "in_order"
ALL_AFTER_AN_IMPORT = "all_after_an_import"

CLAUSES = [
    (
        STRUCT_007,
        0,
        (
            "The order is docstring, `__future__`, dunder "
            "assignments, imports."
        ),
        IN_ORDER,
        ALL_AFTER_AN_IMPORT,
    ),
    (
        STRUCT_007,
        0,
        "A dunder assignment after an import is out of order.",
        "no_docstring",
        ALL_AFTER_AN_IMPORT,
    ),
    (
        STRUCT_007,
        0,
        "Each late dunder assignment is reported.",
        IN_ORDER,
        "two_dunders_after_an_import",
    ),
    (
        STRUCT_007,
        0,
        "A dunder assignment after the code is out of order.",
        IN_ORDER,
        "a_dunder_after_the_code",
    ),
    (
        STRUCT_007,
        0,
        "`__all__ +=` is a dunder assignment.",
        IN_ORDER,
        "an_augmented_all_after_an_import",
    ),
    (
        STRUCT_007,
        0,
        "An annotated dunder assignment is a dunder assignment.",
        IN_ORDER,
        "an_annotated_dunder_after_an_import",
    ),
    (
        STRUCT_007,
        0,
        (
            "Code is not judged, and an import after code is "
            "IMP-003's."
        ),
        "code_before_an_import",
        ALL_AFTER_AN_IMPORT,
    ),
    (
        STRUCT_007,
        0,
        "A file with only imports is in order.",
        "imports_only",
        ALL_AFTER_AN_IMPORT,
    ),
    (
        STRUCT_007,
        0,
        "A name that is not a dunder is not a dunder assignment.",
        "a_name_that_is_not_a_dunder",
        ALL_AFTER_AN_IMPORT,
    ),
]
