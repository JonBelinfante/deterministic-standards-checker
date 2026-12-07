# python-kind: library
"""The clauses of HDR-005, one for each statement."""

__all__ = ["CLAUSES"]

HDR_005 = "HDR-005"
ORDINARY_COMMENTS = "ordinary_comments"
NOQA = "noqa"

CLAUSES = [
    (
        HDR_005,
        0,
        "A comment with `noqa` fails.",
        ORDINARY_COMMENTS,
        NOQA,
    ),
    (
        HDR_005,
        0,
        "A `noqa` with a code fails.",
        ORDINARY_COMMENTS,
        "noqa_with_a_code",
    ),
    (
        HDR_005,
        0,
        "A `type: ignore` comment fails.",
        ORDINARY_COMMENTS,
        "type_ignore",
    ),
    (
        HDR_005,
        0,
        "A `type: ignore` with a code fails.",
        ORDINARY_COMMENTS,
        "type_ignore_with_a_code",
    ),
    (
        HDR_005,
        0,
        "White space in the marker does not matter.",
        ORDINARY_COMMENTS,
        "type_ignore_with_no_space",
    ),
    (
        HDR_005,
        0,
        "A `pyright: ignore` comment fails.",
        ORDINARY_COMMENTS,
        "pyright_ignore",
    ),
    (
        HDR_005,
        0,
        "A `mypy:` directive fails.",
        ORDINARY_COMMENTS,
        "mypy_directive",
    ),
    (
        HDR_005,
        0,
        "A `pylint: disable` comment fails.",
        ORDINARY_COMMENTS,
        "pylint_disable",
    ),
    (
        HDR_005,
        0,
        "A `nosec` comment fails.",
        ORDINARY_COMMENTS,
        "nosec",
    ),
    (
        HDR_005,
        0,
        "A `fmt: off` comment fails.",
        ORDINARY_COMMENTS,
        "fmt_off",
    ),
    (
        HDR_005,
        0,
        "A `fmt: skip` comment fails.",
        ORDINARY_COMMENTS,
        "fmt_skip",
    ),
    (
        HDR_005,
        0,
        "An `isort: skip` comment fails.",
        ORDINARY_COMMENTS,
        "isort_skip",
    ),
    (
        HDR_005,
        0,
        "A `pragma: no cover` comment fails.",
        ORDINARY_COMMENTS,
        "pragma_no_cover",
    ),
    (
        HDR_005,
        0,
        "The marker is found in upper case.",
        ORDINARY_COMMENTS,
        "upper_case",
    ),
    (
        HDR_005,
        0,
        "The marker is found in mixed case.",
        ORDINARY_COMMENTS,
        "mixed_case",
    ),
    (
        HDR_005,
        0,
        "A marker in an inline comment fails.",
        ORDINARY_COMMENTS,
        "inline",
    ),
    (
        HDR_005,
        0,
        "A marker after other words in a comment fails.",
        ORDINARY_COMMENTS,
        "in_the_middle_of_a_comment",
    ),
    (
        HDR_005,
        0,
        "A string that holds a marker is not a comment.",
        "the_word_in_a_string",
        NOQA,
    ),
    (
        HDR_005,
        0,
        "A word that only looks like a marker is not one.",
        "a_word_that_only_looks_like_one",
        NOQA,
    ),
    (
        HDR_005,
        0,
        "Each comment with a marker is reported.",
        ORDINARY_COMMENTS,
        "every_comment_is_reported",
    ),
    (
        HDR_005,
        0,
        "A comment with two markers is one finding.",
        ORDINARY_COMMENTS,
        "two_markers_in_one_comment_are_one_finding",
    ),
    (
        HDR_005,
        0,
        (
            "Bytes that are not text are judged by LAY-001 and not "
            "here."
        ),
        "not_text",
        NOQA,
    ),
]
