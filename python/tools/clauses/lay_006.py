# python-kind: library
"""The clauses of LAY-006, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "LAY-006",
        0,
        (
            "A comment line of 72 characters passes and one of 73 "
            "fails."
        ),
        "comment_of_72",
        "comment_of_73",
    ),
    (
        "LAY-006",
        0,
        (
            "A docstring line of 72 characters passes and one of 73 "
            "fails."
        ),
        "docstring_line_of_72",
        "docstring_line_of_73",
    ),
    (
        "LAY-006",
        0,
        "An inline comment is judged by LAY-005 and not here.",
        "an_inline_comment_is_lay_005",
        "comment_of_73",
    ),
    (
        "LAY-006",
        0,
        "A comment line with only a URL is exempt.",
        "a_url_only_comment",
        "comment_of_73",
    ),
    (
        "LAY-006",
        0,
        "A docstring line with only a URL is exempt.",
        "a_url_only_docstring_line",
        "docstring_line_of_73",
    ),
    (
        "LAY-006",
        0,
        "A string that is not a docstring is judged by LAY-005.",
        "a_long_string_that_is_not_a_docstring",
        "docstring_line_of_73",
    ),
    (
        "LAY-006",
        0,
        "The indentation of a comment line counts.",
        "comment_of_72",
        "an_indented_comment_counts_its_indentation",
    ),
    (
        "LAY-006",
        0,
        "A class docstring is judged.",
        "docstring_line_of_72",
        "a_class_docstring",
    ),
    (
        "LAY-006",
        0,
        "A function docstring is judged.",
        "docstring_line_of_72",
        "a_function_docstring",
    ),
    (
        "LAY-006",
        0,
        "Every long line is reported.",
        "docstring_line_of_72",
        "every_line_is_reported",
    ),
    (
        "LAY-006",
        0,
        "A test comment is judged too.",
        "comment_of_72",
        "a_test_comment",
    ),
    (
        "LAY-006",
        0,
        "A comment is judged in a file that does not parse.",
        "comment_of_72",
        "a_comment_in_a_file_that_does_not_parse",
    ),
]
