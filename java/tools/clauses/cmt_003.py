# python-kind: library
"""The clauses of CMT-003, one for each statement.

A comment that holds one of the nine markers `NOPMD`, `NOSONAR`,
`CHECKSTYLE:OFF`, `CHECKSTYLE:ON`, `noinspection`, `@formatter:off`,
`@formatter:on`, `fmt:off` and `fmt:on`, in any letter case, is a
finding. The finding is at the first character of the comment (the `//`
or the `/*`), not at the marker (the standard's default position for a
comment), once for each fault. The rule looks at every kind of comment:
`//`, `/* ... */` and Javadoc, and at a comment after code on the same
line. A marker in a string literal is not in a comment. The rule is for
every kind: a file of kind application, library or test is judged, and
so is a file with no valid kind line. A file that does not parse is
judged by STRUCT-001 only.

Jon's readings (Q192): (1) several markers in one comment are one
finding for the comment, at its first character; (2) the marker counts
anywhere in the comment, not only at its start; (3) a marker is found as
a substring, in any letter case, with no space allowed inside it, so
`NOSONARQUBE` and `fmt:offset` are findings and `CHECKSTYLE: OFF` (with
a space) is not.
"""

__all__ = ["CLAUSES"]

CMT_003 = "CMT-003"
PROSE = "tool_names_in_prose"
NOSONAR = "nosonar"

CLAUSES = [
    (
        CMT_003,
        0,
        "A comment with `NOPMD` fails, at the first character of the comment.",
        PROSE,
        "nopmd",
    ),
    (
        CMT_003,
        0,
        "A comment with `NOSONAR` fails.",
        PROSE,
        NOSONAR,
    ),
    (
        CMT_003,
        0,
        "A comment with `CHECKSTYLE:OFF` fails.",
        PROSE,
        "checkstyle_off",
    ),
    (
        CMT_003,
        0,
        "A comment with `CHECKSTYLE:ON` fails.",
        PROSE,
        "checkstyle_on",
    ),
    (
        CMT_003,
        0,
        "A comment with `noinspection` fails.",
        PROSE,
        "noinspection",
    ),
    (
        CMT_003,
        0,
        "A comment with `@formatter:off` fails.",
        PROSE,
        "formatter_off",
    ),
    (
        CMT_003,
        0,
        "A comment with `@formatter:on` fails.",
        PROSE,
        "formatter_on",
    ),
    (
        CMT_003,
        0,
        "A comment with `fmt:off` fails.",
        PROSE,
        "fmt_off",
    ),
    (
        CMT_003,
        0,
        "A comment with `fmt:on` fails.",
        PROSE,
        "fmt_on",
    ),
    (
        CMT_003,
        0,
        (
            "The marker is found in any letter case: `nosonar`, `NoPmd`, "
            "`Checkstyle:Off` and `FMT:OFF` each fail."
        ),
        PROSE,
        "letter_case",
    ),
    (
        CMT_003,
        0,
        "A marker in a `/* ... */` comment fails, at the `/*`.",
        PROSE,
        "block_comment",
    ),
    (
        CMT_003,
        0,
        (
            "A marker on a later line of a block comment is reported at "
            "the `/*`, not at the marker."
        ),
        PROSE,
        "block_comment_second_line",
    ),
    (
        CMT_003,
        0,
        "A marker in a Javadoc comment fails, at the `/**`.",
        PROSE,
        "javadoc_comment",
    ),
    (
        CMT_003,
        0,
        (
            "A marker in a comment after code on the same line fails, at "
            "the `//`."
        ),
        PROSE,
        "trailing_comment",
    ),
    (
        CMT_003,
        0,
        (
            "Once for each fault: two comments with a marker are two "
            "findings."
        ),
        PROSE,
        "two_comments",
    ),
    (
        CMT_003,
        0,
        (
            "A comment that names a tool, with none of the nine markers, "
            "is not judged."
        ),
        PROSE,
        NOSONAR,
    ),
    (
        CMT_003,
        0,
        (
            "A marker in a string literal is not in a comment: not "
            "judged."
        ),
        "marker_in_string",
        NOSONAR,
    ),
    (
        CMT_003,
        0,
        (
            "A comment with several markers is one finding, at the "
            "first character of the comment."
        ),
        PROSE,
        "two_markers_one_comment",
    ),
    (
        CMT_003,
        0,
        "A marker in the middle of the prose of a comment fails.",
        PROSE,
        "marker_mid_prose",
    ),
    (
        CMT_003,
        0,
        (
            "A marker is found as a substring: `NOSONARQUBE` and "
            "`fmt:offset` fail."
        ),
        PROSE,
        "marker_in_longer_word",
    ),
    (
        CMT_003,
        0,
        "A marker with a space inside it (`CHECKSTYLE: OFF`) is not judged.",
        "marker_with_space",
        NOSONAR,
    ),
    (
        CMT_003,
        0,
        "A file of kind application is judged.",
        PROSE,
        "application_kind",
    ),
    (
        CMT_003,
        0,
        "A file of kind test is judged.",
        PROSE,
        "test_kind_judged",
    ),
    (
        CMT_003,
        0,
        "A file with no valid kind line is judged: the rule is for all kinds.",
        PROSE,
        "no_kind_line",
    ),
    (
        CMT_003,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        NOSONAR,
    ),
]
