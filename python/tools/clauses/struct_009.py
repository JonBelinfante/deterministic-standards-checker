# python-kind: library
"""The clauses of STRUCT-009, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "STRUCT-009",
        0,
        "A library declares itself on line 1.",
        "library_on_line_1",
        "no_declaration",
    ),
    (
        "STRUCT-009",
        0,
        "After a shebang, the declaration is on line 2.",
        "script_after_a_shebang",
        "line_3",
    ),
    (
        "STRUCT-009",
        0,
        "Without a shebang, line 2 is too late.",
        "library_on_line_1",
        "line_2_without_a_shebang",
    ),
    (
        "STRUCT-009",
        0,
        "A test declares itself on line 1.",
        "test_on_line_1",
        "no_declaration",
    ),
    (
        "STRUCT-009",
        0,
        "The kind is script, library or test, in lower case.",
        "library_on_line_1",
        "misspelt_kind",
    ),
    (
        "STRUCT-009",
        0,
        "The kind is in lower case.",
        "library_on_line_1",
        "upper_case_kind",
    ),
    (
        "STRUCT-009",
        0,
        "There is a space after the hash.",
        "library_on_line_1",
        "no_space_after_the_hash",
    ),
    (
        "STRUCT-009",
        0,
        "There is a space after the colon.",
        "library_on_line_1",
        "no_space_after_the_colon",
    ),
    (
        "STRUCT-009",
        0,
        "Nothing follows the kind.",
        "library_on_line_1",
        "trailing_space",
    ),
    (
        "STRUCT-009",
        0,
        "A line inside a docstring is not a declaration.",
        "library_on_line_1",
        "in_a_docstring",
    ),
]
