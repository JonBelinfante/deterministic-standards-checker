# python-kind: library
"""The clauses of LAY-006, one for each statement."""

__all__ = ["CLAUSES"]

LAY_006 = "LAY-006"
COMMENT_OF_72 = "comment_of_72"
COMMENT_OF_73 = "comment_of_73"
DOCSTRING_LINE_OF_72 = "docstring_line_of_72"
DOCSTRING_LINE_OF_73 = "docstring_line_of_73"

CLAUSES = [
    (
        LAY_006,
        0,
        (
            "A comment line of 72 characters passes and one of 73 "
            "fails."
        ),
        COMMENT_OF_72,
        COMMENT_OF_73,
    ),
    (
        LAY_006,
        0,
        (
            "A docstring line of 72 characters passes and one of 73 "
            "fails."
        ),
        DOCSTRING_LINE_OF_72,
        DOCSTRING_LINE_OF_73,
    ),
    (
        LAY_006,
        0,
        "An inline comment is judged by LAY-005 and not here.",
        "an_inline_comment_is_lay_005",
        COMMENT_OF_73,
    ),
    (
        LAY_006,
        0,
        "A comment line with only a URL is exempt.",
        "a_url_only_comment",
        COMMENT_OF_73,
    ),
    (
        LAY_006,
        0,
        "A docstring line with only a URL is exempt.",
        "a_url_only_docstring_line",
        DOCSTRING_LINE_OF_73,
    ),
    (
        LAY_006,
        0,
        "A string that is not a docstring is judged by LAY-005.",
        "a_long_string_that_is_not_a_docstring",
        DOCSTRING_LINE_OF_73,
    ),
    (
        LAY_006,
        0,
        "The indentation of a comment line counts.",
        COMMENT_OF_72,
        "an_indented_comment_counts_its_indentation",
    ),
    (
        LAY_006,
        0,
        "A class docstring is judged.",
        DOCSTRING_LINE_OF_72,
        "a_class_docstring",
    ),
    (
        LAY_006,
        0,
        "A function docstring is judged.",
        DOCSTRING_LINE_OF_72,
        "a_function_docstring",
    ),
    (
        LAY_006,
        0,
        "Every long line is reported.",
        DOCSTRING_LINE_OF_72,
        "every_line_is_reported",
    ),
    (
        LAY_006,
        0,
        "A test comment is judged too.",
        COMMENT_OF_72,
        "a_test_comment",
    ),
    (
        LAY_006,
        0,
        "A comment is judged in a file that does not parse.",
        COMMENT_OF_72,
        "a_comment_in_a_file_that_does_not_parse",
    ),
]
