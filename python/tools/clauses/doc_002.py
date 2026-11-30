# python-kind: library
"""The clauses of DOC-002, one for each statement."""

__all__ = ["CLAUSES"]

DOC_002 = "DOC-002"
ONE_LINE_DOCSTRINGS = "one_line_docstrings"
SINGLE_QUOTES = "single_quotes"

CLAUSES = [
    (
        DOC_002,
        0,
        "A docstring uses triple double quotes.",
        ONE_LINE_DOCSTRINGS,
        SINGLE_QUOTES,
    ),
    (
        DOC_002,
        0,
        "Triple single quotes fail.",
        ONE_LINE_DOCSTRINGS,
        "triple_single_quotes",
    ),
    (
        DOC_002,
        0,
        "Single double quotes fail.",
        ONE_LINE_DOCSTRINGS,
        "double_quotes",
    ),
    (
        DOC_002,
        0,
        "The summary ends in a full stop.",
        ONE_LINE_DOCSTRINGS,
        "no_full_stop",
    ),
    (
        DOC_002,
        0,
        "The summary is one sentence.",
        ONE_LINE_DOCSTRINGS,
        "two_sentences",
    ),
    (
        DOC_002,
        0,
        "The summary is on the first line.",
        ONE_LINE_DOCSTRINGS,
        "an_empty_first_line",
    ),
    (
        DOC_002,
        0,
        "A one-line docstring closes on the same line.",
        ONE_LINE_DOCSTRINGS,
        "a_one_line_docstring_that_closes_below",
    ),
    (
        DOC_002,
        0,
        "A class docstring is judged.",
        ONE_LINE_DOCSTRINGS,
        "a_class_docstring",
    ),
    (
        DOC_002,
        0,
        "A module docstring is judged.",
        ONE_LINE_DOCSTRINGS,
        "a_module_docstring",
    ),
    (
        DOC_002,
        0,
        "The summary ends on its first line.",
        "a_long_docstring",
        "a_summary_that_runs_on",
    ),
    (
        DOC_002,
        0,
        "A raw docstring is allowed.",
        "a_raw_docstring",
        SINGLE_QUOTES,
    ),
    (
        DOC_002,
        0,
        "A long docstring is allowed.",
        "a_long_docstring",
        "no_full_stop",
    ),
    (
        DOC_002,
        0,
        "Both faults of one docstring are reported.",
        ONE_LINE_DOCSTRINGS,
        "every_fault_is_reported",
    ),
    (
        DOC_002,
        0,
        "A file with no docstring has nothing to judge.",
        "no_docstring",
        SINGLE_QUOTES,
    ),
]
