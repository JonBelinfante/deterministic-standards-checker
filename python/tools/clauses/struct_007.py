# python-kind: library
"""The clauses of STRUCT-007, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "STRUCT-007",
        0,
        (
            "The order is docstring, `__future__`, dunder "
            "assignments, imports."
        ),
        "in_order",
        "all_after_an_import",
    ),
    (
        "STRUCT-007",
        0,
        "A dunder assignment after an import is out of order.",
        "no_docstring",
        "all_after_an_import",
    ),
    (
        "STRUCT-007",
        0,
        "Each late dunder assignment is reported.",
        "in_order",
        "two_dunders_after_an_import",
    ),
    (
        "STRUCT-007",
        0,
        "A dunder assignment after the code is out of order.",
        "in_order",
        "a_dunder_after_the_code",
    ),
    (
        "STRUCT-007",
        0,
        "`__all__ +=` is a dunder assignment.",
        "in_order",
        "an_augmented_all_after_an_import",
    ),
    (
        "STRUCT-007",
        0,
        "An annotated dunder assignment is a dunder assignment.",
        "in_order",
        "an_annotated_dunder_after_an_import",
    ),
    (
        "STRUCT-007",
        0,
        (
            "Code is not judged, and an import after code is "
            "IMP-003's."
        ),
        "code_before_an_import",
        "all_after_an_import",
    ),
    (
        "STRUCT-007",
        0,
        "A file with only imports is in order.",
        "imports_only",
        "all_after_an_import",
    ),
    (
        "STRUCT-007",
        0,
        "A name that is not a dunder is not a dunder assignment.",
        "a_name_that_is_not_a_dunder",
        "all_after_an_import",
    ),
]
