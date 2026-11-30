# python-kind: library
"""The clauses of LAY-011, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "LAY-011",
        0,
        "A string uses double quotes.",
        "double_quotes",
        "single_quotes",
    ),
    (
        "LAY-011",
        0,
        "An empty string uses double quotes.",
        "double_quotes",
        "an_empty_single_quoted_string",
    ),
    (
        "LAY-011",
        0,
        "A string with an apostrophe uses double quotes.",
        "double_quotes_with_an_apostrophe",
        "an_apostrophe_in_single_quotes",
    ),
    (
        "LAY-011",
        0,
        (
            "A string with a double quote and no single quote may use "
            "single quotes."
        ),
        "a_double_quote_inside_single_quotes",
        "single_quotes_with_no_double_quote",
    ),
    (
        "LAY-011",
        0,
        "A bytes literal uses double quotes.",
        "prefixed_strings",
        "a_bytes_with_single_quotes",
    ),
    (
        "LAY-011",
        0,
        "A raw string uses double quotes.",
        "prefixed_strings",
        "a_raw_string_with_single_quotes",
    ),
    (
        "LAY-011",
        0,
        "An f-string uses double quotes.",
        "prefixed_strings",
        "an_f_string_with_single_quotes",
    ),
    (
        "LAY-011",
        0,
        (
            "An f-string may use single quotes to hold a double "
            "quote."
        ),
        "an_f_string_with_double_quotes_inside_single",
        "an_f_string_with_single_quotes",
    ),
    (
        "LAY-011",
        0,
        "A multi-line string uses triple double quotes.",
        "triple_double_quotes",
        "triple_single_quotes_over_lines",
    ),
    (
        "LAY-011",
        0,
        "A string on one line does not use triple single quotes.",
        "triple_double_quotes",
        "triple_single_quotes",
    ),
    (
        "LAY-011",
        0,
        "A docstring uses triple double quotes.",
        "triple_double_quotes",
        "a_docstring_with_triple_single_quotes",
    ),
    (
        "LAY-011",
        0,
        "An escaped double quote in double quotes is allowed.",
        "an_escaped_quote_in_double_quotes",
        "single_quotes",
    ),
    (
        "LAY-011",
        0,
        "Every string is judged.",
        "double_quotes",
        "every_string_is_reported",
    ),
]
