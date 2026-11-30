# python-kind: library
"""The clauses of LAY-011, one for each statement."""

__all__ = ["CLAUSES"]

LAY_011 = "LAY-011"
DOUBLE_QUOTES = "double_quotes"
PREFIXED_STRINGS = "prefixed_strings"
TRIPLE_DOUBLE_QUOTES = "triple_double_quotes"

CLAUSES = [
    (
        LAY_011,
        0,
        "A string uses double quotes.",
        DOUBLE_QUOTES,
        "single_quotes",
    ),
    (
        LAY_011,
        0,
        "An empty string uses double quotes.",
        DOUBLE_QUOTES,
        "an_empty_single_quoted_string",
    ),
    (
        LAY_011,
        0,
        "A string with an apostrophe uses double quotes.",
        "double_quotes_with_an_apostrophe",
        "an_apostrophe_in_single_quotes",
    ),
    (
        LAY_011,
        0,
        (
            "A string with a double quote and no single quote may use "
            "single quotes."
        ),
        "a_double_quote_inside_single_quotes",
        "single_quotes_with_no_double_quote",
    ),
    (
        LAY_011,
        0,
        "A bytes literal uses double quotes.",
        PREFIXED_STRINGS,
        "a_bytes_with_single_quotes",
    ),
    (
        LAY_011,
        0,
        "A raw string uses double quotes.",
        PREFIXED_STRINGS,
        "a_raw_string_with_single_quotes",
    ),
    (
        LAY_011,
        0,
        "An f-string uses double quotes.",
        PREFIXED_STRINGS,
        "an_f_string_with_single_quotes",
    ),
    (
        LAY_011,
        0,
        (
            "An f-string may use single quotes to hold a double "
            "quote."
        ),
        "an_f_string_with_double_quotes_inside_single",
        "an_f_string_with_single_quotes",
    ),
    (
        LAY_011,
        0,
        "A multi-line string uses triple double quotes.",
        TRIPLE_DOUBLE_QUOTES,
        "triple_single_quotes_over_lines",
    ),
    (
        LAY_011,
        0,
        "A string on one line does not use triple single quotes.",
        TRIPLE_DOUBLE_QUOTES,
        "triple_single_quotes",
    ),
    (
        LAY_011,
        0,
        "A docstring uses triple double quotes.",
        TRIPLE_DOUBLE_QUOTES,
        "a_docstring_with_triple_single_quotes",
    ),
    (
        LAY_011,
        0,
        "An escaped double quote in double quotes is allowed.",
        "an_escaped_quote_in_double_quotes",
        "single_quotes",
    ),
    (
        LAY_011,
        0,
        "Every string is judged.",
        DOUBLE_QUOTES,
        "every_string_is_reported",
    ),
]
