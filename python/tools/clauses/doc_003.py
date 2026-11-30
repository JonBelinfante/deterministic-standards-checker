# python-kind: library
"""The clauses of DOC-003, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "DOC-003",
        0,
        "A long docstring has a blank line after the summary.",
        "a_long_docstring_in_form",
        "no_blank_line_after_the_summary",
    ),
    (
        "DOC-003",
        0,
        "A long docstring closes on its own line.",
        "a_long_docstring_in_form",
        "the_closing_quotes_on_the_last_line",
    ),
    (
        "DOC-003",
        0,
        "Both faults of one docstring are reported.",
        "a_long_docstring_in_form",
        "both_faults",
    ),
    (
        "DOC-003",
        0,
        "A class docstring is judged.",
        "a_long_docstring_in_form",
        "a_class_docstring",
    ),
    (
        "DOC-003",
        0,
        "A module docstring is judged.",
        "a_module_docstring_in_form",
        "a_module_docstring",
    ),
    (
        "DOC-003",
        0,
        "A one-line docstring is not judged here.",
        "a_one_line_docstring",
        "no_blank_line_after_the_summary",
    ),
]
