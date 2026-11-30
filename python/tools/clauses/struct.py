# python-kind: library
"""The clauses of the STRUCT rules, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "STRUCT-001",
        0,
        "A file that has a syntax error fails, at line 1.",
        "parses",
        "syntax_error",
    ),
    (
        "STRUCT-001",
        0,
        "A file that nests brackets deeper than 100 levels fails.",
        "brackets_at_the_limit",
        "brackets_beyond_the_limit",
    ),
    (
        "STRUCT-001",
        0,
        (
            "A file with an integer literal of more than 4,000 digits "
            "fails."
        ),
        "digits_at_the_limit",
        "digits_beyond_the_limit",
    ),
    (
        "STRUCT-001",
        0,
        "A file with a null byte fails, at the line of the byte.",
        "parses",
        "null_byte",
    ),
    (
        "STRUCT-001",
        0,
        (
            "A file with a form newer than 3.12 is judged by "
            "STRUCT-002 and not here."
        ),
        "newer_form",
        "syntax_error",
    ),
    (
        "STRUCT-001",
        0,
        (
            "Bytes that are not text are judged by LAY-001 and not "
            "here."
        ),
        "not_text",
        "syntax_error",
    ),
    (
        "STRUCT-002",
        0,
        "A type-parameter default on a function fails.",
        "plain",
        "default_on_a_function",
    ),
    (
        "STRUCT-002",
        0,
        "A type-parameter default on a class fails.",
        "no_default_on_a_class",
        "default_on_a_class",
    ),
    (
        "STRUCT-002",
        0,
        "A type-parameter default on a type alias fails.",
        "alias",
        "default_on_an_alias",
    ),
    (
        "STRUCT-002",
        0,
        "A template string fails.",
        "strings",
        "template_string",
    ),
    (
        "STRUCT-002",
        0,
        "A raw template string fails.",
        "strings",
        "raw_template_string",
    ),
    (
        "STRUCT-002",
        0,
        "An except clause with two classes and no brackets fails.",
        "except_with_brackets",
        "except_without_brackets",
    ),
    (
        "STRUCT-002",
        0,
        "Each form is reported, in the order of the file.",
        "plain",
        "all_three_forms",
    ),
    (
        "STRUCT-002",
        0,
        (
            "Bytes that are not text are judged by LAY-001 and not "
            "here."
        ),
        "not_text",
        "default_on_a_function",
    ),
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
