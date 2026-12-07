# python-kind: library
"""The clauses of DOC-003, one for each statement."""

__all__ = ["CLAUSES"]

DOC_003 = "DOC-003"
A_LONG_DOCSTRING_IN_FORM = "a_long_docstring_in_form"

CLAUSES = [
    (
        DOC_003,
        0,
        "A long docstring has a blank line after the summary.",
        A_LONG_DOCSTRING_IN_FORM,
        "no_blank_line_after_the_summary",
    ),
    (
        DOC_003,
        0,
        "A long docstring closes on its own line.",
        A_LONG_DOCSTRING_IN_FORM,
        "the_closing_quotes_on_the_last_line",
    ),
    (
        DOC_003,
        0,
        "Both faults of one docstring are reported.",
        A_LONG_DOCSTRING_IN_FORM,
        "both_faults",
    ),
    (
        DOC_003,
        0,
        "A class docstring is judged.",
        A_LONG_DOCSTRING_IN_FORM,
        "a_class_docstring",
    ),
    (
        DOC_003,
        0,
        "A module docstring is judged.",
        "a_module_docstring_in_form",
        "a_module_docstring",
    ),
    (
        DOC_003,
        0,
        "A one-line docstring is not judged here.",
        "a_one_line_docstring",
        "no_blank_line_after_the_summary",
    ),
]
