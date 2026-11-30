# python-kind: library
"""The clauses of STRUCT-009, one for each statement."""

__all__ = ["CLAUSES"]

STRUCT_009 = "STRUCT-009"
LIBRARY_ON_LINE_1 = "library_on_line_1"

CLAUSES = [
    (
        STRUCT_009,
        0,
        "A library declares itself on line 1.",
        LIBRARY_ON_LINE_1,
        "no_declaration",
    ),
    (
        STRUCT_009,
        0,
        "After a shebang, the declaration is on line 2.",
        "script_after_a_shebang",
        "line_3",
    ),
    (
        STRUCT_009,
        0,
        "Without a shebang, line 2 is too late.",
        LIBRARY_ON_LINE_1,
        "line_2_without_a_shebang",
    ),
    (
        STRUCT_009,
        0,
        "A test declares itself on line 1.",
        "test_on_line_1",
        "no_declaration",
    ),
    (
        STRUCT_009,
        0,
        "The kind is script, library or test, in lower case.",
        LIBRARY_ON_LINE_1,
        "misspelt_kind",
    ),
    (
        STRUCT_009,
        0,
        "The kind is in lower case.",
        LIBRARY_ON_LINE_1,
        "upper_case_kind",
    ),
    (
        STRUCT_009,
        0,
        "There is a space after the hash.",
        LIBRARY_ON_LINE_1,
        "no_space_after_the_hash",
    ),
    (
        STRUCT_009,
        0,
        "There is a space after the colon.",
        LIBRARY_ON_LINE_1,
        "no_space_after_the_colon",
    ),
    (
        STRUCT_009,
        0,
        "Nothing follows the kind.",
        LIBRARY_ON_LINE_1,
        "trailing_space",
    ),
    (
        STRUCT_009,
        0,
        "A line inside a docstring is not a declaration.",
        LIBRARY_ON_LINE_1,
        "in_a_docstring",
    ),
]
