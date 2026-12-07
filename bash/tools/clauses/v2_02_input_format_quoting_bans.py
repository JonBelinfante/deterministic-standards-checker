# python-kind: library
"""Clauses for PRS, FMT, LAY, WSP, QUO and BAN.

Version 2 clauses for PRS, FMT, LAY, WSP, QUO and BAN, apart from those
already written in v2_01. Row: rule, 0, what that part of the rule text
requires, a passing sample, a failing sample.
"""

__all__ = ["CLAUSES"]

PRS_001 = "PRS-001"
VALID = "valid"
PRS_002 = "PRS-002"
CLEAN = "clean"
FMT_001 = "FMT-001"
BODY_INDENTED = "body-indented"
FMT_002 = "FMT-002"
CLOSERS_ALIGNED = "closers-aligned"
FMT_003 = "FMT-003"
BRACE_ON_SAME_LINE = "brace-on-same-line"
BRACE_ON_NEXT_LINE = "brace-on-next-line"
FMT_004 = "FMT-004"
CONTINUATION_TWO_SPACES = "continuation-two-spaces"
FMT_007 = "FMT-007"
SPACES_INSIDE_PARENTHESES = "spaces-inside-parentheses"
FMT_008 = "FMT-008"
SINGLE_SPACES = "single-spaces"
C_STYLE_FOR_SEMICOLONS_SPACED = "c-style-for-semicolons-spaced"
LAY_001 = "LAY-001"
TAB_INDENT = "tab-indent"

CLAUSES = [
    # PRS-001: the file must parse.
    (
        PRS_001, 0,
        "A complete script, including constructs that other rules ban, "
        "parses.",
        "banned-but-valid",
        "unclosed-if",
    ),
    (
        PRS_001, 0,
        "An `if` with no `fi` does not parse.",
        VALID,
        "unclosed-if",
    ),
    (
        PRS_001, 0,
        "A quotation mark that is never closed does not parse.",
        VALID,
        "unclosed-quote",
    ),
    (
        PRS_001, 0,
        "A `fi` with no `if` does not parse.",
        "function",
        "stray-fi",
    ),
    (
        PRS_001, 0,
        "A branch with no command in it does not parse.",
        VALID,
        "empty-then-branch",
    ),
    (
        PRS_001, 0,
        "A here-document with no closing delimiter does not parse.",
        "function",
        "unclosed-here-document",
    ),
    (
        PRS_001, 0,
        "A branch `else` with no command in it does not parse.",
        "else-branch-with-a-command",
        "empty-else-branch",
    ),
    (
        PRS_001, 0,
        "A loop body with no command in it does not parse.",
        "loop-body-with-a-command",
        "empty-do-body",
    ),
    (
        PRS_001, 0,
        "An empty `{ }` group does not parse.",
        "group-with-a-command",
        "empty-group",
    ),
    (
        PRS_001, 0,
        "An empty `( )` subshell does not parse.",
        "subshell-with-a-command",
        "empty-subshell",
    ),
    (
        PRS_001, 0,
        "An empty `[[ ]]` does not parse.",
        "test-with-an-expression",
        "empty-test",
    ),
    (
        PRS_001, 0,
        "An empty `(( ))` does not parse.",
        "arithmetic-with-an-expression",
        "empty-arithmetic",
    ),
    (
        PRS_001, 0,
        "A `{` with no `}` does not parse.",
        "closed-group",
        "unclosed-group",
    ),
    (
        PRS_001, 0,
        "A `(` with no `)` does not parse.",
        "closed-subshell",
        "unclosed-subshell",
    ),
    (
        PRS_001, 0,
        "A `case` with no `esac` does not parse.",
        "closed-case",
        "unclosed-case",
    ),
    (
        PRS_001, 0,
        "A loop with no `done` does not parse.",
        "closed-loop",
        "unclosed-loop",
    ),
    (
        PRS_001, 0,
        "A `[[` with no `]]` does not parse.",
        "closed-test",
        "unclosed-test",
    ),
    (
        PRS_001, 0,
        "A `$(` with no `)` does not parse.",
        "closed-command-substitution",
        "unclosed-command-substitution",
    ),
    (
        PRS_001, 0,
        "A `${` with no `}` does not parse.",
        "closed-parameter-expansion",
        "unclosed-parameter-expansion",
    ),
    (
        PRS_001, 0,
        "A backtick that is never closed does not parse.",
        "closed-backtick",
        "unclosed-backtick",
    ),
    (
        PRS_001, 0,
        "A `$((` with no `))` does not parse.",
        "closed-arithmetic-expansion",
        "unclosed-arithmetic-expansion",
    ),
    # PRS-002: UTF-8, no byte-order mark, LF line endings, and a final
    # newline.
    (
        PRS_002, 0,
        "A byte-order mark at the start of the file is reported.",
        CLEAN,
        "byte-order-mark",
    ),
    (
        PRS_002, 0,
        "Windows line endings (CRLF) are reported, once for the file.",
        CLEAN,
        "crlf",
    ),
    (
        PRS_002, 0,
        "A carriage return on its own, as an old Mac line ending, is "
        "reported.",
        CLEAN,
        "lone-carriage-return",
    ),
    (
        PRS_002, 0,
        "A file that mixes LF and CRLF line endings is reported.",
        CLEAN,
        "mixed-line-endings",
    ),
    (
        PRS_002, 0,
        "Bytes that are not valid UTF-8 are reported.",
        "utf8-text",
        "invalid-utf8",
    ),
    (
        PRS_002, 0,
        "A file that does not end with a newline is reported.",
        CLEAN,
        "no-final-newline",
    ),
    (
        PRS_002, 0,
        "An empty file, which has no final newline, is reported.",
        CLEAN,
        "empty",
    ),
    (
        PRS_002, 0,
        "Extra blank lines at the end are not an encoding fault.",
        "extra-final-newlines",
        "no-final-newline",
    ),
    # FMT-001: the body of a compound command is indented exactly two
    # spaces deeper than its opener.
    (
        FMT_001, 0,
        "A body indented by two spaces is accepted.",
        BODY_INDENTED,
        "body-four-spaces",
    ),
    (
        FMT_001, 0,
        "A body indented by four spaces is reported.",
        BODY_INDENTED,
        "body-four-spaces",
    ),
    (
        FMT_001, 0,
        "The rule applies to nested compound commands.",
        BODY_INDENTED,
        "nested-if",
    ),
    # FMT-002: closers line up with their openers.
    (
        FMT_002, 0,
        "`fi`, `done`, `esac`, `}` and `)` at the indent of the line that "
        "opened the block are accepted.",
        CLOSERS_ALIGNED,
        "fi-indented",
    ),
    (
        FMT_002, 0,
        "A `fi` indented more than its `if` is reported.",
        CLOSERS_ALIGNED,
        "fi-indented",
    ),
    (
        FMT_002, 0,
        "An `else` that does not line up with its `if` is reported.",
        CLOSERS_ALIGNED,
        "else-misaligned",
    ),
    # FMT-003: braces and multi-line groups.
    (
        FMT_003, 0,
        "A function written `name() {` on one line is accepted.",
        BRACE_ON_SAME_LINE,
        BRACE_ON_NEXT_LINE,
    ),
    (
        FMT_003, 0,
        "A `{` on the line after the function name is reported.",
        BRACE_ON_SAME_LINE,
        BRACE_ON_NEXT_LINE,
    ),
    (
        FMT_003, 0,
        "A function body written on the line of its brace is not FMT-003's "
        "concern.",
        "one-line-function",
        BRACE_ON_NEXT_LINE,
    ),
    (
        FMT_003, 0,
        "A group of one command written wholly on one line is accepted.",
        "one-statement-group-on-one-line",
        "group-with-a-statement-on-the-opener-line",
    ),
    (
        FMT_003, 0,
        "A closer attached to the last command is left to LAY-004.",
        "closer-attached-to-the-last-command",
        BRACE_ON_NEXT_LINE,
    ),
    (
        FMT_003, 0,
        "A multi-line `{ }` group with a command on the opener's line is "
        "reported.",
        BRACE_ON_SAME_LINE,
        "group-with-a-statement-on-the-opener-line",
    ),
    (
        FMT_003, 0,
        "A group of several commands written on one line is reported.",
        BRACE_ON_SAME_LINE,
        "group-on-one-line",
    ),
    (
        FMT_003, 0,
        "A multi-line subshell with its opener alone on its line is accepted.",
        "multi-line-subshell-opener-alone",
        "subshell-with-a-command-on-the-opener-line",
    ),
    (
        FMT_003, 0,
        "A multi-line subshell with a command on the opener's line is "
        "reported.",
        "multi-line-subshell-opener-alone",
        "subshell-with-a-command-on-the-opener-line",
    ),
    # FMT-004: continuation lines are indented two spaces from the line
    # they continue.
    (
        FMT_004, 0,
        "A continuation line indented two spaces is accepted.",
        CONTINUATION_TWO_SPACES,
        "continuation-too-deep",
    ),
    (
        FMT_004, 0,
        "A continuation line indented more than two spaces is reported.",
        CONTINUATION_TWO_SPACES,
        "continuation-too-deep",
    ),
    (
        FMT_004, 0,
        "The same applies to a line that continues a pipeline.",
        CONTINUATION_TWO_SPACES,
        "pipe-continuation-too-deep",
    ),
    # FMT-005: a comment on its own line has the indent of the code line
    # that follows.
    (
        "FMT-005", 0,
        "A comment indented like the code below it is accepted.",
        "comment-aligned",
        "comment-flush-left",
    ),
    (
        "FMT-005", 0,
        "A comment at the left margin above indented code is reported.",
        "comment-aligned",
        "comment-flush-left",
    ),
    # FMT-007: array literals.
    (
        FMT_007, 0,
        "A short array on one line, `name=(a b c)`, is accepted.",
        "short-array",
        SPACES_INSIDE_PARENTHESES,
    ),
    (
        FMT_007, 0,
        "A space after `(` or before `)` in a one-line array is reported.",
        "short-array",
        SPACES_INSIDE_PARENTHESES,
    ),
    (
        FMT_007, 0,
        "A long array with one element per line is accepted.",
        "long-array",
        SPACES_INSIDE_PARENTHESES,
    ),
    # FMT-008: one space between arguments, none before `;`, case
    # patterns, C-style for headers.
    (
        FMT_008, 0,
        "A single space between a command and its arguments is accepted.",
        SINGLE_SPACES,
        "space-before-semicolon",
    ),
    (
        FMT_008, 0,
        "A space before `;` is reported.",
        SINGLE_SPACES,
        "space-before-semicolon",
    ),
    (
        FMT_008, 0,
        "A space before `)` in a case pattern is reported.",
        SINGLE_SPACES,
        "space-before-case-parenthesis",
    ),
    (
        FMT_008, 0,
        "In a C-style `for` header, a missing space after `;` is reported.",
        C_STYLE_FOR_SEMICOLONS_SPACED,
        "c-style-for-missing-space-after-a-semicolon",
    ),
    (
        FMT_008, 0,
        "In a C-style `for` header, an assignment without spaces is reported.",
        C_STYLE_FOR_SEMICOLONS_SPACED,
        "c-style-for-assignment-without-spaces",
    ),
    (
        FMT_008, 0,
        "In a C-style `for` header, `+ - * / % ^` without spaces are "
        "reported.",
        C_STYLE_FOR_SEMICOLONS_SPACED,
        "c-style-for-arithmetic-without-spaces",
    ),
    # LAY-001: indent with two spaces; no tabs outside quoted strings
    # and here-document bodies.
    (
        LAY_001, 0,
        "Indentation with spaces is accepted.",
        "spaces",
        TAB_INDENT,
    ),
    (
        LAY_001, 0,
        "A tab used for indentation is reported.",
        "spaces",
        TAB_INDENT,
    ),
    (
        LAY_001, 0,
        "A tab inside a quoted string is data and is accepted.",
        "tab-inside-string",
        TAB_INDENT,
    ),
    (
        LAY_001, 0,
        "A tab inside a here-document body is data and is accepted.",
        "tab-in-a-here-document",
        TAB_INDENT,
    ),
    # LAY-002: top-level groups are separated by exactly one blank line.
    (
        "LAY-002", 0,
        "Groups separated by one blank line are accepted.",
        "groups-separated",
        "no-blank-between-groups",
    ),
]
