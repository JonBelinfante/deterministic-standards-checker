# python-kind: library
"""The clauses of HDR-004, one for each statement."""

__all__ = ["CLAUSES"]

HDR_004 = "HDR-004"
USAGE_AND_EXIT_CODES = "usage_and_exit_codes"
NO_SECTIONS = "no_sections"

CLAUSES = [
    (
        HDR_004,
        0,
        "A script's docstring has `Usage:` and `Exit codes:`.",
        USAGE_AND_EXIT_CODES,
        NO_SECTIONS,
    ),
    (
        HDR_004,
        0,
        "A script's docstring has a `Usage:` section.",
        USAGE_AND_EXIT_CODES,
        "no_usage",
    ),
    (
        HDR_004,
        0,
        "A script's docstring has an `Exit codes:` section.",
        USAGE_AND_EXIT_CODES,
        "no_exit_codes",
    ),
    (
        HDR_004,
        0,
        "`Usage:` comes before `Exit codes:`.",
        USAGE_AND_EXIT_CODES,
        "wrong_order",
    ),
    (
        HDR_004,
        0,
        "A section heading ends in a colon.",
        USAGE_AND_EXIT_CODES,
        "no_colons",
    ),
    (
        HDR_004,
        0,
        "A section heading is on a line of its own.",
        USAGE_AND_EXIT_CODES,
        "text_on_the_heading_line",
    ),
    (
        HDR_004,
        0,
        "The sections come after the summary line.",
        USAGE_AND_EXIT_CODES,
        "usage_as_the_summary",
    ),
    (
        HDR_004,
        0,
        "A script with no docstring is judged by HDR-002.",
        "a_script_with_no_docstring_is_hdr_002",
        NO_SECTIONS,
    ),
    (
        HDR_004,
        0,
        "A library is not judged by this rule.",
        "a_library_is_not_judged",
        NO_SECTIONS,
    ),
    (
        HDR_004,
        0,
        "A test is not judged by this rule.",
        "a_test_is_not_judged",
        NO_SECTIONS,
    ),
]
