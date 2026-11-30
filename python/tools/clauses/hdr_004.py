# python-kind: library
"""The clauses of HDR-004, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "HDR-004",
        0,
        "A script's docstring has `Usage:` and `Exit codes:`.",
        "usage_and_exit_codes",
        "no_sections",
    ),
    (
        "HDR-004",
        0,
        "A script's docstring has a `Usage:` section.",
        "usage_and_exit_codes",
        "no_usage",
    ),
    (
        "HDR-004",
        0,
        "A script's docstring has an `Exit codes:` section.",
        "usage_and_exit_codes",
        "no_exit_codes",
    ),
    (
        "HDR-004",
        0,
        "`Usage:` comes before `Exit codes:`.",
        "usage_and_exit_codes",
        "wrong_order",
    ),
    (
        "HDR-004",
        0,
        "A section heading ends in a colon.",
        "usage_and_exit_codes",
        "no_colons",
    ),
    (
        "HDR-004",
        0,
        "A section heading is on a line of its own.",
        "usage_and_exit_codes",
        "text_on_the_heading_line",
    ),
    (
        "HDR-004",
        0,
        "The sections come after the summary line.",
        "usage_and_exit_codes",
        "usage_as_the_summary",
    ),
    (
        "HDR-004",
        0,
        "A script with no docstring is judged by HDR-002.",
        "a_script_with_no_docstring_is_hdr_002",
        "no_sections",
    ),
    (
        "HDR-004",
        0,
        "A library is not judged by this rule.",
        "a_library_is_not_judged",
        "no_sections",
    ),
    (
        "HDR-004",
        0,
        "A test is not judged by this rule.",
        "a_test_is_not_judged",
        "no_sections",
    ),
]
