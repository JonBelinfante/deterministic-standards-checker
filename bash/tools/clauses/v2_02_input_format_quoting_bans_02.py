# python-kind: library
"""Clauses for PRS, FMT, LAY, WSP, QUO and BAN, part 2."""

__all__ = ["CLAUSES"]

LAY_002 = "LAY-002"
GROUPS_SEPARATED = "groups-separated"
LAY_003 = "LAY-003"
THEN_ON_THE_IF_LINE = "then-on-the-if-line"
LAY_004 = "LAY-004"
ONE_COMMAND_PER_LINE = "one-command-per-line"
LAY_005 = "LAY-005"
LINE_OVER_LIMIT = "line-over-limit"
LAY_011 = "LAY-011"
CASE_ON_SEPARATE_LINES = "case-on-separate-lines"
WSP_001 = "WSP-001"
CLEAN = "clean"
TRAILING_SPACE = "trailing-space"
WSP_002 = "WSP-002"
TIDY_BLANK_LINES = "tidy-blank-lines"
WSP_003 = "WSP-003"
SINGLE_SPACES = "single-spaces"
GROUPING_PARENTHESES_TIGHT = "grouping-parentheses-tight"
WSP_004 = "WSP-004"
COMMENTS_SPACED = "comments-spaced"
WSP_005 = "WSP-005"
BRACKET_SPACING = "bracket-spacing"

CLAUSES = [
    (
        LAY_002, 0,
        "Two groups with no blank line between them are reported.",
        GROUPS_SEPARATED,
        "no-blank-between-groups",
    ),
    (
        LAY_002, 0,
        "Two blank lines between groups are reported.",
        GROUPS_SEPARATED,
        "two-blanks-between-groups",
    ),
    (
        LAY_002, 0,
        "A blank line inside a group is reported.",
        GROUPS_SEPARATED,
        "blank-inside-a-group",
    ),
    (
        LAY_002, 0,
        "The environment block and the other constants are separate groups, "
        "with one blank line between.",
        "environment-block-then-constants",
        "environment-block-runs-into-constants",
    ),
    (
        LAY_002, 0,
        "A comment belongs to the function directly below it.",
        "comment-stays-with-its-function",
        "no-blank-between-groups",
    ),
    # LAY-003: `then` and `do` share the line with `if`, `while` and
    # `for`.
    (
        LAY_003, 0,
        "`; then` on the line of the `if` is accepted.",
        THEN_ON_THE_IF_LINE,
        "then-on-next-line",
    ),
    (
        LAY_003, 0,
        "`then` on the line after the `if` is reported.",
        THEN_ON_THE_IF_LINE,
        "then-on-next-line",
    ),
    (
        LAY_003, 0,
        "`do` on the line after a loop header is reported.",
        THEN_ON_THE_IF_LINE,
        "do-on-next-line",
    ),
    (
        LAY_003, 0,
        "`then` on the line after an `elif` is reported.",
        THEN_ON_THE_IF_LINE,
        "then-after-elif",
    ),
    # LAY-004: one command per line.
    (
        LAY_004, 0,
        "One command on each line is accepted.",
        ONE_COMMAND_PER_LINE,
        "two-commands",
    ),
    (
        LAY_004, 0,
        "Two commands on one line are reported.",
        ONE_COMMAND_PER_LINE,
        "two-commands",
    ),
    (
        LAY_004, 0,
        "A `;` that ends a command is reported.",
        ONE_COMMAND_PER_LINE,
        "trailing-semicolon",
    ),
    (
        LAY_004, 0,
        "An `if` written on one line is reported.",
        ONE_COMMAND_PER_LINE,
        "one-line-if",
    ),
    # LAY-005 to LAY-010: thresholds.
    (
        LAY_005, 0,
        "A line within `max_line_length` is accepted.",
        "short-line",
        LINE_OVER_LIMIT,
    ),
    (
        LAY_005, 0,
        "A line longer than `max_line_length` is reported.",
        "short-line",
        LINE_OVER_LIMIT,
    ),
    (
        LAY_005, 0,
        "A long line inside a here-document body is exempt.",
        "long-line-in-heredoc",
        LINE_OVER_LIMIT,
    ),
    (
        "LAY-006", 0,
        "A function of exactly `max_function_lines` lines is accepted.",
        "function-at-limit",
        "function-over-limit",
    ),
    (
        "LAY-006", 0,
        "A function longer than `max_function_lines` is reported.",
        "function-at-limit",
        "function-over-limit",
    ),
    (
        "LAY-007", 0,
        "Blocks nested three deep inside a function are accepted.",
        "three-levels",
        "four-levels",
    ),
    (
        "LAY-007", 0,
        "Blocks nested four deep are reported.",
        "three-levels",
        "four-levels",
    ),
    (
        "LAY-008", 0,
        "A list of `&&` or `||` three long is accepted.",
        "chain-of-three",
        "chain-of-four",
    ),
    (
        "LAY-008", 0,
        "A list four long is reported.",
        "chain-of-three",
        "chain-of-four",
    ),
    (
        "LAY-009", 0,
        "A pipeline of four stages is accepted.",
        "four-stages",
        "five-stages",
    ),
    (
        "LAY-009", 0,
        "A pipeline of five stages is reported.",
        "four-stages",
        "five-stages",
    ),
    (
        "LAY-010", 0,
        "A file within `max_file_lines` is accepted.",
        "short-file",
        "file-over-limit",
    ),
    (
        "LAY-010", 0,
        "A file longer than `max_file_lines` is reported.",
        "short-file",
        "file-over-limit",
    ),
    # LAY-011: case layout.
    (
        LAY_011, 0,
        "A pattern, its body indented two spaces, and `;;` each on their own "
        "lines are accepted.",
        CASE_ON_SEPARATE_LINES,
        "whole-item-on-one-line",
    ),
    (
        LAY_011, 0,
        "A pattern and its body on one line are reported.",
        CASE_ON_SEPARATE_LINES,
        "pattern-and-body-on-one-line",
    ),
    (
        LAY_011, 0,
        "`;;` on the same line as the body is reported.",
        CASE_ON_SEPARATE_LINES,
        "terminator-after-body",
    ),
    (
        LAY_011, 0,
        "A whole case item written on one line is reported.",
        CASE_ON_SEPARATE_LINES,
        "whole-item-on-one-line",
    ),
    # WSP-001: no trailing whitespace.
    (
        WSP_001, 0,
        "Lines with no trailing whitespace are accepted.",
        CLEAN,
        TRAILING_SPACE,
    ),
    (
        WSP_001, 0,
        "A trailing space is reported.",
        CLEAN,
        TRAILING_SPACE,
    ),
    (
        WSP_001, 0,
        "A trailing tab is reported.",
        CLEAN,
        "trailing-tab",
    ),
    (
        WSP_001, 0,
        "A blank line that holds spaces is reported.",
        CLEAN,
        "blank-line-with-spaces",
    ),
    (
        WSP_001, 0,
        "Whitespace inside a string or here-document is data and is accepted.",
        "space-inside-string",
        TRAILING_SPACE,
    ),
    (
        WSP_001, 0,
        "Trailing spaces inside a here-document body are data too.",
        "space-inside-heredoc",
        TRAILING_SPACE,
    ),
    # WSP-002: blank lines.
    (
        WSP_002, 0,
        "Single blank lines between blocks are accepted.",
        TIDY_BLANK_LINES,
        "two-blank-lines",
    ),
    (
        WSP_002, 0,
        "Two blank lines in a row are reported.",
        TIDY_BLANK_LINES,
        "two-blank-lines",
    ),
    (
        WSP_002, 0,
        "A blank line directly after an opener is reported.",
        TIDY_BLANK_LINES,
        "blank-after-opener",
    ),
    (
        WSP_002, 0,
        "A blank line directly before a closer is reported.",
        TIDY_BLANK_LINES,
        "blank-before-closer",
    ),
    (
        WSP_002, 0,
        "A blank line at the start of the file is reported.",
        TIDY_BLANK_LINES,
        "blank-at-start",
    ),
    (
        WSP_002, 0,
        "A blank line at the end of the file is reported.",
        TIDY_BLANK_LINES,
        "blank-at-end",
    ),
    # WSP-003: runs of spaces, grouping parentheses and C-style for
    # headers.
    (
        WSP_003, 0,
        "Single spaces between words are accepted.",
        SINGLE_SPACES,
        "extra-spaces",
    ),
    (
        WSP_003, 0,
        "A run of two or more spaces between words is reported.",
        SINGLE_SPACES,
        "extra-spaces",
    ),
    (
        WSP_003, 0,
        "Spaces used to align columns are reported.",
        SINGLE_SPACES,
        "alignment-padding",
    ),
    (
        WSP_003, 0,
        "A space just inside a grouping parenthesis of `[[ ]]` is reported.",
        GROUPING_PARENTHESES_TIGHT,
        "space-inside-a-test-grouping-parenthesis",
    ),
    (
        WSP_003, 0,
        "A space before the closing grouping parenthesis is reported.",
        GROUPING_PARENTHESES_TIGHT,
        "space-before-the-closing-grouping-parenthesis",
    ),
    (
        WSP_003, 0,
        "The same applies inside `(( ))`.",
        GROUPING_PARENTHESES_TIGHT,
        "space-inside-an-arithmetic-grouping-parenthesis",
    ),
    (
        WSP_003, 0,
        "Padding inside a C-style `for` header is reported.",
        GROUPING_PARENTHESES_TIGHT,
        "c-style-for-padding",
    ),
    (
        WSP_003, 0,
        "A space before a comma in a C-style `for` header is reported.",
        GROUPING_PARENTHESES_TIGHT,
        "c-style-for-space-before-a-comma",
    ),
    # WSP-004: inline comments.
    (
        WSP_004, 0,
        "One space before `#` and one after it are accepted.",
        COMMENTS_SPACED,
        "extra-space-before-inline-comment",
    ),
    (
        WSP_004, 0,
        "Two spaces before an inline comment are reported.",
        COMMENTS_SPACED,
        "extra-space-before-inline-comment",
    ),
    (
        WSP_004, 0,
        "No space after `#` is reported.",
        COMMENTS_SPACED,
        "no-space-after-hash",
    ),
    (
        WSP_004, 0,
        "Two spaces after `#` are reported.",
        COMMENTS_SPACED,
        "two-spaces-after-hash",
    ),
    # WSP-005: spacing inside brackets.
    (
        WSP_005, 0,
        "One space inside `[[ ]]` and `(( ))` is accepted.",
        BRACKET_SPACING,
        "double-bracket-spaces",
    ),
    (
        WSP_005, 0,
        "More than one space after `[[` is reported.",
        BRACKET_SPACING,
        "double-bracket-spaces",
    ),
    (
        WSP_005, 0,
        "Arithmetic written without the inner spaces is reported.",
        BRACKET_SPACING,
        "arithmetic-without-spaces",
    ),
    (
        WSP_005, 0,
        "A space just inside `$( )` is reported.",
        BRACKET_SPACING,
        "command-substitution-spaces",
    ),
    (
        WSP_005, 0,
        "A function head that is not `name() {` is reported.",
        BRACKET_SPACING,
        "function-head",
    ),
    (
        WSP_005, 0,
        "A C-style `for` header with no space just inside `((` and `))` is "
        "accepted.",
        "c-style-for-canonical",
        "c-style-for-space-just-inside",
    ),
    (
        WSP_005, 0,
        "An empty part of a C-style `for` header is written `(( ; ; ))`.",
        "c-style-for-empty-parts",
        "c-style-for-empty-parts-without-spaces",
    ),
    (
        WSP_005, 0,
        "Two spaces before `]]` or before `}` are reported.",
        BRACKET_SPACING,
        "two-spaces-before-the-closer",
    ),
    (
        WSP_005, 0,
        "The heads `f () {`, `f(){` and `f()  {` are each reported.",
        BRACKET_SPACING,
        "function-heads",
    ),
    # WSP-006: operator spacing.
    (
        "WSP-006", 0,
        "One space either side of `|`, `>` and `<` is accepted.",
        "operator-spacing",
        "pipe-without-spaces",
    ),
    (
        "WSP-006", 0,
        "A pipe with no spaces is reported.",
        "operator-spacing",
        "pipe-without-spaces",
    ),
]
