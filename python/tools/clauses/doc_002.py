# python-kind: library
"""The clauses of DOC-002, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "DOC-002",
        0,
        "A docstring uses triple double quotes.",
        "one_line_docstrings",
        "single_quotes",
    ),
    (
        "DOC-002",
        0,
        "Triple single quotes fail.",
        "one_line_docstrings",
        "triple_single_quotes",
    ),
    (
        "DOC-002",
        0,
        "Single double quotes fail.",
        "one_line_docstrings",
        "double_quotes",
    ),
    (
        "DOC-002",
        0,
        "The summary ends in a full stop.",
        "one_line_docstrings",
        "no_full_stop",
    ),
    (
        "DOC-002",
        0,
        "The summary is one sentence.",
        "one_line_docstrings",
        "two_sentences",
    ),
    (
        "DOC-002",
        0,
        "The summary is on the first line.",
        "one_line_docstrings",
        "an_empty_first_line",
    ),
    (
        "DOC-002",
        0,
        "A one-line docstring closes on the same line.",
        "one_line_docstrings",
        "a_one_line_docstring_that_closes_below",
    ),
    (
        "DOC-002",
        0,
        "A class docstring is judged.",
        "one_line_docstrings",
        "a_class_docstring",
    ),
    (
        "DOC-002",
        0,
        "A module docstring is judged.",
        "one_line_docstrings",
        "a_module_docstring",
    ),
    (
        "DOC-002",
        0,
        "The summary ends on its first line.",
        "a_long_docstring",
        "a_summary_that_runs_on",
    ),
    (
        "DOC-002",
        0,
        "A raw docstring is allowed.",
        "a_raw_docstring",
        "single_quotes",
    ),
    (
        "DOC-002",
        0,
        "A long docstring is allowed.",
        "a_long_docstring",
        "no_full_stop",
    ),
    (
        "DOC-002",
        0,
        "Both faults of one docstring are reported.",
        "one_line_docstrings",
        "every_fault_is_reported",
    ),
    (
        "DOC-002",
        0,
        "A file with no docstring has nothing to judge.",
        "no_docstring",
        "single_quotes",
    ),
]
