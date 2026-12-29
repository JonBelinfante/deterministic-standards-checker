# python-kind: library
"""The clauses of LAY-005, one for each statement."""

__all__ = ["CLAUSES"]

LAY_005 = "LAY-005"
EXACTLY_100 = "exactly_100_characters"
ONE_OVER_100 = "one_over_100"
URL_WITH_WORDS_BEFORE = "url_with_words_before"
URL_WITH_WORDS_AFTER = "url_with_words_after"

TEXT_BLOCK_LINE_IS_EXEMPT = "text_block_line_is_exempt"
URL_AFTER_LINE_COMMENT = "url_after_line_comment"

CLAUSES = [
    (
        LAY_005,
        0,
        (
            "A line of 100 characters passes; one of 101 fails, "
            "at column 101."
        ),
        EXACTLY_100,
        ONE_OVER_100,
    ),
    (
        LAY_005,
        0,
        "A code line that is too long fails, at column 101.",
        EXACTLY_100,
        "long_code_line",
    ),
    (
        LAY_005,
        0,
        "Once per line: a line of 150 characters gives one finding.",
        EXACTLY_100,
        "line_of_150",
    ),
    (
        LAY_005,
        0,
        "Each line that is too long gives its own finding.",
        EXACTLY_100,
        "two_long_lines",
    ),
    (
        LAY_005,
        0,
        (
            "Characters are counted, not bytes or UTF-16 units: "
            "100 of them pass and 101 fail."
        ),
        "multibyte_100_characters",
        "multibyte_101_characters",
    ),
    (
        LAY_005,
        0,
        "A `package` line is exempt; a comment that looks like one is not.",
        "package_line_is_exempt",
        "comment_that_looks_like_package",
    ),
    (
        LAY_005,
        0,
        "An `import` line is exempt; a comment that looks like one is not.",
        "import_line_is_exempt",
        "comment_that_looks_like_import",
    ),
    (
        LAY_005,
        0,
        (
            "A line inside a text block is exempt; a string literal "
            "is not a text block."
        ),
        TEXT_BLOCK_LINE_IS_EXEMPT,
        "long_code_line",
    ),
    (
        LAY_005,
        0,
        "A line whose only content is a URL is exempt.",
        "url_only_line",
        URL_WITH_WORDS_BEFORE,
    ),
    (
        LAY_005,
        0,
        "A `//` marker, blanks and one URL count as only a URL.",
        URL_AFTER_LINE_COMMENT,
        URL_WITH_WORDS_AFTER,
    ),
    (
        LAY_005,
        0,
        "A `*` marker, blanks and one URL count as only a URL.",
        "url_after_star",
        URL_WITH_WORDS_BEFORE,
    ),
    (
        LAY_005,
        0,
        "A `/**` marker, blanks and one URL count as only a URL.",
        "url_after_javadoc_open",
        URL_WITH_WORDS_AFTER,
    ),
    (
        LAY_005,
        0,
        "A URL may start with `http://` as well as `https://`.",
        "http_url_is_exempt",
        URL_WITH_WORDS_BEFORE,
    ),
    (
        LAY_005,
        0,
        "Only `http://` and `https://` count as a URL: `ftp://` does not.",
        URL_AFTER_LINE_COMMENT,
        "ftp_url_is_not_exempt",
    ),
    (
        LAY_005,
        0,
        (
            "The line with the opening delimiter of a text block is "
            "judged, not exempt."
        ),
        TEXT_BLOCK_LINE_IS_EXEMPT,
        "long_opening_delimiter_line",
    ),
    (
        LAY_005,
        0,
        (
            "The line with the closing delimiter of a text block is "
            "judged, not exempt."
        ),
        TEXT_BLOCK_LINE_IS_EXEMPT,
        "long_closing_delimiter_line",
    ),
    (
        LAY_005,
        0,
        "The blanks between the marker and the URL are optional.",
        "url_right_after_marker",
        URL_WITH_WORDS_BEFORE,
    ),
    (
        LAY_005,
        0,
        "A URL in a string literal is not exempt: code is not a comment.",
        URL_AFTER_LINE_COMMENT,
        "url_in_string",
    ),
]
