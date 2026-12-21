# python-kind: library
"""The clauses of BODY-006 and BODY-007."""

__all__ = ["CLAUSES"]

BODY_006 = "BODY-006"
BODY_007 = "BODY-007"

COMPACT = "compact"
NO_EDGE_PIPES = "no-edge-pipes"
IN_QUOTE = "table-in-block-quote"
CRLF = "crlf"
NO_TABLE = "no-table"
CELLS_PASS = "same-cells-in-every-row"
TOO_FEW = "row-with-too-few-cells"
TOO_MANY = "row-with-too-many-cells"
OTHER_STYLE = "delimiter-row-of-another-style"

CLAUSES = [
    (
        BODY_006,
        0,
        "A table with one space around each cell, the delimiter row"
        " included, follows the compact style; a delimiter row with no"
        " space breaks it, at that row",
        COMPACT,
        OTHER_STYLE,
    ),
    (
        BODY_006,
        0,
        "A table with no space around its cells follows the tight style;"
        " a row with a space breaks it",
        "tight",
        "two-spaces-on-one-row",
    ),
    (
        BODY_006,
        0,
        "A row of no space in a compact table is a finding at that row",
        COMPACT,
        "no-space-on-one-row",
    ),
    (
        BODY_006,
        0,
        "A table that mixes compact and tight rows is judged by the"
        " style that fewer of its rows break",
        COMPACT,
        "compact-and-tight-rows",
    ),
    (
        BODY_006,
        0,
        "A table whose pipes line up on every row follows the aligned"
        " style, whatever the padding of each cell",
        "aligned",
        "pipes-out-of-line",
    ),
    (
        BODY_006,
        0,
        "Pipes that line up with different padding inside the cells"
        " follow the aligned style",
        "aligned-with-different-padding",
        "pipes-out-of-line",
    ),
    (
        BODY_006,
        0,
        "A tie between styles goes to compact, then tight, then aligned,"
        " and each row that breaks the chosen style is a finding",
        COMPACT,
        "two-rows-out-of-style",
    ),
    (
        BODY_006,
        0,
        "A wide character such as an emoji or a CJK character counts for"
        " two columns, so a table aligned by sight follows the aligned"
        " style, and one aligned by character count does not",
        "aligned-wide-characters",
        "wide-character-counted-as-one",
    ),
    (
        BODY_006,
        0,
        "CJK characters count for two columns in the aligned style",
        "aligned-cjk",
        "wide-character-counted-as-one",
    ),
    (
        BODY_006,
        0,
        "A pipe at the start or at the end of a row is optional",
        NO_EDGE_PIPES,
        NO_EDGE_PIPES,
    ),
    (
        BODY_006,
        0,
        "A cell with no text has one space in the compact style and none"
        " in the tight style",
        "compact-empty-cell",
        "empty-cell-with-two-spaces",
    ),
    (
        BODY_006,
        0,
        "A tight cell with no text is empty",
        "tight-empty-cell",
        "empty-cell-with-two-spaces",
    ),
    (
        BODY_006,
        0,
        "Cells of one character make pipes that line up in a delimiter"
        " row of three hyphens",
        "one-character-cells-line-up",
        OTHER_STYLE,
    ),
    (
        BODY_006,
        0,
        "An escaped pipe is no cell break and no pipe of the style",
        "escaped-pipe-in-a-cell",
        "no-space-on-one-row",
    ),
    (
        BODY_006,
        0,
        "Alignment colons in the delimiter row are part of its cell",
        "alignment-colons",
        OTHER_STYLE,
    ),
    (
        BODY_006,
        0,
        "A table in a block quote is judged on the text after the"
        " quote marker, and its findings are placed after it",
        IN_QUOTE,
        IN_QUOTE,
    ),
    (
        BODY_006,
        0,
        "A line ending in CR LF is judged without its CR",
        CRLF,
        CRLF,
    ),
    (
        BODY_006,
        0,
        "A file with no table has nothing for BODY-006 to judge",
        NO_TABLE,
        OTHER_STYLE,
    ),
    (
        BODY_007,
        0,
        "A row with fewer cells than the header is a finding at its"
        " first character",
        CELLS_PASS,
        TOO_FEW,
    ),
    (
        BODY_007,
        0,
        "A row with more cells than the header is a finding",
        CELLS_PASS,
        TOO_MANY,
    ),
    (
        BODY_007,
        0,
        "Each row that differs is its own finding",
        CELLS_PASS,
        "two-rows",
    ),
    (
        BODY_007,
        0,
        "A line of text directly under a table is a row of one cell",
        CELLS_PASS,
        "text-under-the-table-is-a-row",
    ),
    (
        BODY_007,
        0,
        "A pipe splits cells even in a code span, unless it is escaped",
        "escaped-pipe-is-no-break",
        "unescaped-pipe-in-a-code-span",
    ),
    (
        BODY_007,
        0,
        "A row of pipes with one empty cell has one cell",
        "empty-cells-count",
        "row-of-one-empty-cell",
    ),
    (
        BODY_007,
        0,
        "A pipe at the start or at the end of a row is optional, and"
        " two at the start make an empty cell",
        "edge-pipe-on-some-rows",
        "two-edge-pipes-make-an-empty-cell",
    ),
    (
        BODY_007,
        0,
        "A table with no rows after the delimiter row has nothing to"
        " compare",
        "table-with-no-rows",
        TOO_FEW,
    ),
    (
        BODY_007,
        0,
        "A table needs no pipes at the edges",
        NO_EDGE_PIPES,
        TOO_MANY,
    ),
    (
        BODY_007,
        0,
        "A table of one column is judged like any other",
        "one-column",
        TOO_MANY,
    ),
    (
        BODY_007,
        0,
        "A header row and a delimiter row of unequal cells are no table,"
        " so no row is compared",
        "unequal-header-and-delimiter-is-no-table",
        TOO_FEW,
    ),
    (
        BODY_007,
        0,
        "A table in a block quote is judged and placed after the quote"
        " marker",
        "table-in-block-quote",
        IN_QUOTE,
    ),
    (
        BODY_007,
        0,
        "A line ending in CR LF is judged without its CR",
        "crlf",
        CRLF,
    ),
    (
        BODY_007,
        0,
        "A file with no table has nothing for BODY-007 to judge",
        NO_TABLE,
        TOO_FEW,
    ),
]
