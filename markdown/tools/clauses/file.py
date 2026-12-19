# python-kind: library
"""The clauses of FILE-001 to FILE-003.

The FILE-001 text says how the other rules treat a byte order mark and a
file that is not UTF-8. Those clauses are listed under FILE-002,
FILE-003 and FILE-004, because their samples can show only those rules'
findings.
"""

__all__ = ["CLAUSES"]

FILE_001 = "FILE-001"
FILE_002 = "FILE-002"
FILE_003 = "FILE-003"
FILE_004 = "FILE-004"

UTF8_PLAIN = "utf8_plain"
UTF8_MULTIBYTE = "utf8_multibyte"
BOM = "bom"

LF_ONLY = "lf_only"
CRLF = "crlf"
NOT_UTF8_LF = "not_utf8_lf"

SPACES_ONLY = "spaces_only"
FENCED_BACKTICK = "fenced_backtick"
FENCED_IN_LIST = "fenced_in_list"
TAB_AFTER_FENCE_BLOCK = "tab_after_fence_block"
TAB_AFTER_LIST_MARKER = "tab_after_list_marker"
UTF8_TAB = "utf8_tab"

CLEAN = "clean"
EMPTY = "empty"

TRAILING_SPACE = "trailing_space"

CLAUSES = [
    (
        FILE_001,
        0,
        "The file is UTF-8: multi-byte characters pass, a Latin-1 byte fails.",
        UTF8_MULTIBYTE,
        "latin1",
    ),
    (
        FILE_001,
        0,
        "A continuation byte with no lead byte is not UTF-8.",
        UTF8_MULTIBYTE,
        "lone_continuation",
    ),
    (
        FILE_001,
        0,
        "A multi-byte sequence cut short at the end of the file is not UTF-8.",
        UTF8_MULTIBYTE,
        "truncated_at_end",
    ),
    (
        FILE_001,
        0,
        "An encoded surrogate is not UTF-8.",
        UTF8_MULTIBYTE,
        "encoded_surrogate",
    ),
    (
        FILE_001,
        0,
        "A UTF-16 file, with its byte order mark, is not UTF-8.",
        UTF8_PLAIN,
        "utf16le",
    ),
    (FILE_001, 0, "The file has no byte order mark.", UTF8_PLAIN, BOM),
    (
        FILE_001,
        0,
        "An empty file is UTF-8 and passes; a byte order mark alone fails.",
        EMPTY,
        "bom_only",
    ),
    (
        FILE_001,
        0,
        "A character reference naming the byte order mark is not one.",
        "feff_entity",
        BOM,
    ),
    (
        FILE_001,
        0,
        "The finding is at 1:1, wherever the first byte not in UTF-8 is (C6).",
        UTF8_PLAIN,
        "latin1_later_line",
    ),
    (
        FILE_001,
        0,
        "Once per file: bytes not in UTF-8 on two lines give one "
        "finding (C6).",
        UTF8_PLAIN,
        "latin1_two_lines",
    ),
    (
        FILE_001,
        0,
        "Once per file: a byte order mark and bytes not in UTF-8 "
        "give one (C6).",
        UTF8_PLAIN,
        "bom_and_latin1",
    ),
    (
        FILE_001,
        0,
        "Only EF BB BF at the start is a byte order mark (Jon, 17 Dec 2026).",
        "feff_mid_file",
        BOM,
    ),
    (
        FILE_001,
        0,
        "A second mark straight after the first is a character: "
        "one finding (C6).",
        "feff_mid_file",
        "double_bom",
    ),
    (
        FILE_002,
        0,
        "Lines end in LF only: CR line endings fail once, on line 1 (C1, C7).",
        LF_ONLY,
        "cr_only_endings",
    ),
    (FILE_002, 0, "No CR appears before an LF.", LF_ONLY, CRLF),
    (FILE_002, 0, "No CR appears alone, inside a line.", LF_ONLY, "cr_alone"),
    (
        FILE_002,
        0,
        "No CR appears anywhere in the file, inside a fenced code block too.",
        LF_ONLY,
        "cr_in_fenced_code",
    ),
    (
        FILE_002,
        0,
        "Text that names a CR, as `\\r` or `&#13;`, is not a CR.",
        "escaped_cr_text",
        CRLF,
    ),
    (
        FILE_002,
        0,
        "Once per file, at the first CR (C7).",
        LF_ONLY,
        "first_cr_only",
    ),
    (
        FILE_002,
        0,
        "The line of the first CR is counted by LF only (C1).",
        LF_ONLY,
        "mixed_endings",
    ),
    (
        FILE_002,
        0,
        "A CR as the first byte of the file is at 1:1.",
        LF_ONLY,
        "cr_first_byte",
    ),
    (
        FILE_002,
        0,
        "A CR as the last byte of the file, with no LF after it, fails.",
        LF_ONLY,
        "cr_last_byte",
    ),
    (
        FILE_002,
        0,
        "In a UTF-8 file the column counts code points (C2).",
        LF_ONLY,
        "code_point_column",
    ),
    (
        FILE_002,
        0,
        "A file that is not UTF-8 is still judged by FILE-002 "
        "(FILE-001 text, A7).",
        NOT_UTF8_LF,
        "not_utf8_crlf",
    ),
    (
        FILE_002,
        0,
        "Not UTF-8: each byte before the first CR is one column "
        "(Jon, 17 Dec 2026).",
        NOT_UTF8_LF,
        "not_utf8_byte_column",
    ),
    (
        FILE_002,
        0,
        "A byte order mark is as if absent: it is not counted in "
        "the column (C2).",
        "bom_lf",
        "bom_crlf",
    ),
    (
        FILE_002,
        0,
        "Not UTF-8 but starting EF BB BF: the mark is not counted "
        "(Jon, 17 Dec).",
        NOT_UTF8_LF,
        "not_utf8_bom_column",
    ),
    (
        FILE_003,
        0,
        "No tab character appears in text.",
        SPACES_ONLY,
        "tab_in_text",
    ),
    (
        FILE_003,
        0,
        "A tab that indents a line fails: it makes an indented code block.",
        SPACES_ONLY,
        "tab_indented_code",
    ),
    (
        FILE_003,
        0,
        "A tab after a list marker fails.",
        SPACES_ONLY,
        TAB_AFTER_LIST_MARKER,
    ),
    (
        FILE_003,
        0,
        "A tab alone on a line fails.",
        SPACES_ONLY,
        "tab_alone_on_line",
    ),
    (
        FILE_003,
        0,
        "A tab in the content of a backtick fence passes; one "
        "after the block fails.",
        FENCED_BACKTICK,
        TAB_AFTER_FENCE_BLOCK,
    ),
    (
        FILE_003,
        0,
        "A tab in the content of a tilde fence passes.",
        "fenced_tilde",
        TAB_AFTER_FENCE_BLOCK,
    ),
    (
        FILE_003,
        0,
        "An unclosed fence runs to the end of its container: a "
        "tab in it passes.",
        "fenced_unclosed",
        TAB_AFTER_FENCE_BLOCK,
    ),
    (
        FILE_003,
        0,
        "The opening fence is not content: a tab in its info string fails.",
        FENCED_BACKTICK,
        "tab_in_info_string",
    ),
    (
        FILE_003,
        0,
        "The closing fence is not content: a tab after it fails.",
        FENCED_BACKTICK,
        "tab_after_closing_fence",
    ),
    (
        FILE_003,
        0,
        "An indented code block is not a fenced code block.",
        FENCED_BACKTICK,
        "tab_in_indented_code",
    ),
    (
        FILE_003,
        0,
        "A code span is not a fenced code block.",
        FENCED_BACKTICK,
        "tab_in_code_span",
    ),
    (
        FILE_003,
        0,
        "An HTML block is not a fenced code block.",
        FENCED_BACKTICK,
        "tab_in_html_block",
    ),
    (
        FILE_003,
        0,
        "A fence indented by a tab is an indented code block, not a fence.",
        FENCED_BACKTICK,
        "tab_indented_fence",
    ),
    (
        FILE_003,
        0,
        "A fence indented three spaces is a fence; four spaces is "
        "indented code.",
        "fenced_three_space_indent",
        "four_space_fence",
    ),
    (
        FILE_003,
        0,
        "A tab split by a fence's indentation and its content "
        "fails (Jon, 17 Dec).",
        "fenced_one_space_indent",
        "split_fence_indent",
    ),
    (
        FILE_003,
        0,
        "A tab split by a block quote marker and content fails (Jon, 17 Dec).",
        "fenced_in_quote",
        "split_quote_marker",
    ),
    (
        FILE_003,
        0,
        "A tab wholly in the content of a fence inside a list item passes.",
        FENCED_IN_LIST,
        TAB_AFTER_LIST_MARKER,
    ),
    (
        FILE_003,
        0,
        "A tab that is wholly list-item indentation inside a "
        "fence is not content.",
        FENCED_IN_LIST,
        "tab_as_list_indent",
    ),
    (
        FILE_003,
        0,
        "A tab split by list-item indentation and fence content "
        "fails (Jon, 17 Dec).",
        FENCED_IN_LIST,
        "split_list_indent",
    ),
    (
        FILE_003,
        0,
        "Once per line, at the line's first tab (C8).",
        SPACES_ONLY,
        "two_tabs_one_line",
    ),
    (
        FILE_003,
        0,
        "Each line with a tab is a finding of its own (C8).",
        SPACES_ONLY,
        "tabs_on_two_lines",
    ),
    (
        FILE_003,
        0,
        "The column counts code points (C2).",
        SPACES_ONLY,
        UTF8_TAB,
    ),
    (
        FILE_003,
        0,
        "A byte order mark is as if absent, for fences and for columns (C2).",
        "bom_fenced",
        "bom_tab",
    ),
    (
        FILE_003,
        0,
        "A file that is not UTF-8 is not judged by FILE-003 "
        "(FILE-001 text, A7).",
        "not_utf8_tab",
        UTF8_TAB,
    ),
    (FILE_004, 0, "No line ends in a space.", CLEAN, TRAILING_SPACE),
    (FILE_004, 0, "No line ends in a tab.", CLEAN, "trailing_tab"),
]
