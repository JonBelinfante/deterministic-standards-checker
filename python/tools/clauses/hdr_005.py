# python-kind: library
"""The clauses of HDR-005, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "HDR-005",
        0,
        "A comment with `noqa` fails.",
        "ordinary_comments",
        "noqa",
    ),
    (
        "HDR-005",
        0,
        "A `noqa` with a code fails.",
        "ordinary_comments",
        "noqa_with_a_code",
    ),
    (
        "HDR-005",
        0,
        "A `type: ignore` comment fails.",
        "ordinary_comments",
        "type_ignore",
    ),
    (
        "HDR-005",
        0,
        "A `type: ignore` with a code fails.",
        "ordinary_comments",
        "type_ignore_with_a_code",
    ),
    (
        "HDR-005",
        0,
        "White space in the marker does not matter.",
        "ordinary_comments",
        "type_ignore_with_no_space",
    ),
    (
        "HDR-005",
        0,
        "A `pyright: ignore` comment fails.",
        "ordinary_comments",
        "pyright_ignore",
    ),
    (
        "HDR-005",
        0,
        "A `mypy:` directive fails.",
        "ordinary_comments",
        "mypy_directive",
    ),
    (
        "HDR-005",
        0,
        "A `pylint: disable` comment fails.",
        "ordinary_comments",
        "pylint_disable",
    ),
    (
        "HDR-005",
        0,
        "A `nosec` comment fails.",
        "ordinary_comments",
        "nosec",
    ),
    (
        "HDR-005",
        0,
        "A `fmt: off` comment fails.",
        "ordinary_comments",
        "fmt_off",
    ),
    (
        "HDR-005",
        0,
        "A `fmt: skip` comment fails.",
        "ordinary_comments",
        "fmt_skip",
    ),
    (
        "HDR-005",
        0,
        "An `isort: skip` comment fails.",
        "ordinary_comments",
        "isort_skip",
    ),
    (
        "HDR-005",
        0,
        "A `pragma: no cover` comment fails.",
        "ordinary_comments",
        "pragma_no_cover",
    ),
    (
        "HDR-005",
        0,
        "The marker is found in upper case.",
        "ordinary_comments",
        "upper_case",
    ),
    (
        "HDR-005",
        0,
        "The marker is found in mixed case.",
        "ordinary_comments",
        "mixed_case",
    ),
    (
        "HDR-005",
        0,
        "A marker in an inline comment fails.",
        "ordinary_comments",
        "inline",
    ),
    (
        "HDR-005",
        0,
        "A marker after other words in a comment fails.",
        "ordinary_comments",
        "in_the_middle_of_a_comment",
    ),
    (
        "HDR-005",
        0,
        "A string that holds a marker is not a comment.",
        "the_word_in_a_string",
        "noqa",
    ),
    (
        "HDR-005",
        0,
        "A word that only looks like a marker is not one.",
        "a_word_that_only_looks_like_one",
        "noqa",
    ),
    (
        "HDR-005",
        0,
        "Each comment with a marker is reported.",
        "ordinary_comments",
        "every_comment_is_reported",
    ),
    (
        "HDR-005",
        0,
        "A comment with two markers is one finding.",
        "ordinary_comments",
        "two_markers_in_one_comment_are_one_finding",
    ),
    (
        "HDR-005",
        0,
        (
            "Bytes that are not text are judged by LAY-001 and not "
            "here."
        ),
        "not_text",
        "noqa",
    ),
]
