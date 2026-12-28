# python-kind: library
"""The clauses of TEST-001, one for each statement.

An annotation named `Disabled` or `Ignore` has an argument that is a string
literal with at least one character that is not white space. The name is
judged by its last part, so `@org.junit.jupiter.api.Disabled` counts, and
nothing is resolved: the file need not import the name. An annotation
without parentheses, one with empty parentheses, one whose argument is an
empty string or a string of white space only, and one whose argument is not
a string literal (a constant, a concatenation) is a finding, at the `@` of
the annotation (the standard's position row for TEST-001). The count is
once for each annotation (the default, once for each fault). The annotation
is judged wherever it stands: on a class, a nested class, a method or a
field. The rule is for a file of kind test only (the Profiles column): a
file of kind application, a file of kind library and a file with no valid
kind line are not judged. A file that does not parse is judged by STRUCT-001
only.

Names that are not `Disabled` or `Ignore` in their last part
(`@DisabledOnOs`, `@DisabledIf`, `@Ignored`, `@com.example.Disabled.Marker`)
are not judged. The `@` of a declaration `@interface Disabled` is a keyword
and not an annotation. The text of an annotation in a comment or a string
is not an annotation.

Approved by Jon: the named form `@Disabled(value = "reason")` counts like
`@Disabled("reason")`; a text block is a string literal; white space is
judged on the value of the literal, so `"\\t"` is white space only and
`"\\""` is not.

Open point, not sampled: the named element `reason`
(`@Disabled(reason = "why")`).
"""

__all__ = ["CLAUSES"]

TEST_001 = "TEST-001"
HAS_REASON = "has_reason"
MARKER_DISABLED = "marker_disabled"
IGNORE_WITH_REASON = "ignore_with_reason"

CLAUSES = [
    (
        TEST_001,
        0,
        (
            "In a file of kind test, `@Disabled` with no parentheses "
            "fails, at the `@` of the annotation, and `@Disabled(\"ABC-123: "
            "fails on the build server\")` with a reason passes, on a "
            "class and on a method."
        ),
        HAS_REASON,
        MARKER_DISABLED,
    ),
    (
        TEST_001,
        0,
        "`@Disabled()` with empty parentheses fails, at its `@`.",
        HAS_REASON,
        "empty_parentheses",
    ),
    (
        TEST_001,
        0,
        "`@Disabled(\"\")`, an empty string, fails, at its `@`.",
        HAS_REASON,
        "empty_string",
    ),
    (
        TEST_001,
        0,
        (
            "A string of white space only fails, each annotation at its "
            "own `@`; a string of one character that is not white space "
            "passes, with or without white space around it."
        ),
        "one_character",
        "spaces_only",
    ),
    (
        TEST_001,
        0,
        (
            "`@Ignore` is judged like `@Disabled`: with no parentheses "
            "it fails, at its `@`, and with a reason it passes."
        ),
        IGNORE_WITH_REASON,
        "ignore_marker",
    ),
    (
        TEST_001,
        0,
        "`@Ignore(\"\")` fails, at its `@`.",
        IGNORE_WITH_REASON,
        "ignore_empty_string",
    ),
    (
        TEST_001,
        0,
        (
            "The name is judged by its last part: a qualified "
            "`@org.junit.jupiter.api.Disabled` and `@org.junit.Ignore` "
            "with no reason fail, at the `@`, and with a reason pass."
        ),
        "qualified_with_reason",
        "qualified_no_reason",
    ),
    (
        TEST_001,
        0,
        (
            "The annotation is judged wherever it stands: on a class, a "
            "field, a method and a nested class each fail."
        ),
        "reasons_everywhere",
        "bare_everywhere",
    ),
    (
        TEST_001,
        0,
        (
            "An annotation that shares its line with other code is "
            "reported at its own `@`, not at column 5."
        ),
        "shares_line_with_reason",
        "shares_line",
    ),
    (
        TEST_001,
        0,
        (
            "An argument that is a constant, `@Disabled(SLOW)` or "
            "`@Disabled(Reasons.SLOW)`, is not a string literal and "
            "fails."
        ),
        HAS_REASON,
        "constant_reason",
    ),
    (
        TEST_001,
        0,
        (
            "An argument that is a concatenation, "
            "`@Disabled(\"ABC-151: \" + \"slow\")`, is not a string "
            "literal and fails."
        ),
        HAS_REASON,
        "concatenation_reason",
    ),
    (
        TEST_001,
        0,
        (
            "An annotation whose argument runs over several lines passes "
            "with a reason, and fails with an empty string, at its `@` "
            "on the first line."
        ),
        "multiline_reason",
        "multiline_empty",
    ),
    (
        TEST_001,
        0,
        (
            "Once for each annotation: two annotations with no reason are "
            "two findings, and an annotation with a reason beside them is "
            "not reported."
        ),
        HAS_REASON,
        "two_findings",
    ),
    (
        TEST_001,
        0,
        (
            "Names that only look like the two are not judged: "
            "`@DisabledOnOs(OS.WINDOWS)`, `@DisabledIf(\"isSlow\")`, "
            "`@Ignored`, `@com.example.Disabled.Marker` and `@Test`."
        ),
        "lookalike_names",
        MARKER_DISABLED,
    ),
    (
        TEST_001,
        0,
        (
            "The `@` of the keyword in a declaration, `@interface "
            "Disabled`, is not an annotation and is not judged."
        ),
        "declares_disabled",
        MARKER_DISABLED,
    ),
    (
        TEST_001,
        0,
        (
            "Text that looks like an annotation in a comment or in a "
            "string is not an annotation."
        ),
        "comment_and_string",
        MARKER_DISABLED,
    ),
    (
        TEST_001,
        0,
        "A file of kind application is not judged.",
        "application_kind",
        MARKER_DISABLED,
    ),
    (
        TEST_001,
        0,
        "A file of kind library is not judged.",
        "library_kind",
        MARKER_DISABLED,
    ),
    (
        TEST_001,
        0,
        (
            "A file with no valid kind line is judged only by the rules "
            "for every kind, so not by this one."
        ),
        "no_kind_line",
        MARKER_DISABLED,
    ),
    (
        TEST_001,
        0,
        (
            "White space is judged on the value of the literal: `\"\\t\"` "
            "and `\"\\n\"` are white space only and fail, each at its "
            "own `@`; `\"\\\"\"` is a character that is not white space "
            "and `\"\\tx\"` has one, so both pass."
        ),
        "escape_character_reason",
        "escape_white_space",
    ),
    (
        TEST_001,
        0,
        (
            "A named element `value` counts like the plain argument: "
            "`@Disabled(value = \"why\")` passes, and `@Disabled(value = "
            "\" \")` and `@Disabled(value = \"\")` fail, each at its "
            "own `@`."
        ),
        "named_value_reason",
        "named_value_blank",
    ),
    (
        TEST_001,
        0,
        (
            "A text block is a string literal: one whose value has a "
            "character that is not white space passes, and one whose "
            "value is empty or white space only fails, at its `@`."
        ),
        "text_block_reason",
        "text_block_blank",
    ),
    (
        TEST_001,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        MARKER_DISABLED,
    ),
    (
        TEST_001,
        0,
        (
            "A text block whose only character that is not white space "
            "is the last one before the closing delimiter has a "
            "reason, and passes."
        ),
        "text_block_last_character",
        "text_block_blank",
    ),
]
