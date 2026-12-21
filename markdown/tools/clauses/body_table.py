# python-kind: library
"""The clauses of BODY-005."""

__all__ = ["CLAUSES"]

BODY_005 = "BODY-005"

TABLE_WITH_BLANK_LINES = "table-with-blank-lines"
TEXT_ABOVE_TABLE = "text-above-table"
BLOCK_QUOTE_BELOW = "block-quote-below-table"

CLAUSES = [
    (
        BODY_005,
        0,
        "A table with a blank line before and after it passes; text"
        " directly above it fails, at the header row",
        TABLE_WITH_BLANK_LINES,
        TEXT_ABOVE_TABLE,
    ),
    (
        BODY_005,
        0,
        "A heading directly above a table fails, at the header row",
        TABLE_WITH_BLANK_LINES,
        "heading-above-table",
    ),
    (
        BODY_005,
        0,
        "A fenced code block directly above a table fails, at the"
        " header row",
        TABLE_WITH_BLANK_LINES,
        "fence-above-table",
    ),
    (
        BODY_005,
        0,
        "A block quote directly under a table fails, at the last row",
        TABLE_WITH_BLANK_LINES,
        BLOCK_QUOTE_BELOW,
    ),
    (
        BODY_005,
        0,
        "A heading directly under a table fails, at the last row",
        TABLE_WITH_BLANK_LINES,
        "heading-below-table",
    ),
    (
        BODY_005,
        0,
        "A fenced code block directly under a table fails, at the last"
        " row",
        TABLE_WITH_BLANK_LINES,
        "fence-below-table",
    ),
    (
        BODY_005,
        0,
        "A list directly under a table fails, at the last row",
        TABLE_WITH_BLANK_LINES,
        "list-below-table",
    ),
    (
        BODY_005,
        0,
        "Both faults of one table are reported, the one before first",
        TABLE_WITH_BLANK_LINES,
        "text-above-and-block-quote-below",
    ),
    (
        BODY_005,
        0,
        "A table that begins the file needs no blank line before it,"
        " and one that ends the file needs none after it",
        "table-first-in-file",
        TEXT_ABOVE_TABLE,
    ),
    (
        BODY_005,
        0,
        "A table that ends the file needs no blank line after it",
        "table-last-in-file",
        BLOCK_QUOTE_BELOW,
    ),
    (
        BODY_005,
        0,
        "A table that follows YAML front matter begins the file",
        "table-after-front-matter",
        "heading-above-table",
    ),
    (
        BODY_005,
        0,
        "A table in a list item that begins on the line of the item's"
        " marker needs no blank line before it; one that ends the item"
        " with the next item directly under it fails",
        "table-in-list-item",
        "list-item-below-table-in-list-item",
    ),
    (
        BODY_005,
        0,
        "Text above a table inside a list item fails, at the header row"
        " after the item's indentation",
        "table-in-list-item",
        "text-above-table-in-list-item",
    ),
    (
        BODY_005,
        0,
        "A line of a block quote that holds only its marker is blank;"
        " text above a table in a block quote fails",
        "table-in-block-quote",
        "text-above-table-in-block-quote",
    ),
    (
        BODY_005,
        0,
        "Lines of only spaces and tabs are blank",
        "blank-lines-of-spaces-and-tabs",
        TEXT_ABOVE_TABLE,
    ),
    (
        BODY_005,
        0,
        "A line ending in CR LF is blank when nothing but white space"
        " comes before the CR",
        "crlf-blank-lines",
        "crlf-no-blank-line",
    ),
    (
        BODY_005,
        0,
        "A delimiter row may hold alignment colons",
        TABLE_WITH_BLANK_LINES,
        "alignment-colons",
    ),
    (
        BODY_005,
        0,
        "Pipes at the start and end of a row are optional",
        TABLE_WITH_BLANK_LINES,
        "no-pipes-at-the-edges",
    ),
    (
        BODY_005,
        0,
        "Lines under a table up to the next blank line or block are"
        " rows, so a line of text there is no fault",
        "row-of-text-under-table",
        BLOCK_QUOTE_BELOW,
    ),
    (
        BODY_005,
        0,
        "Rows with pipes but no delimiter row are no table",
        "pipes-with-no-delimiter-row",
        TEXT_ABOVE_TABLE,
    ),
    (
        BODY_005,
        0,
        "A header row and a delimiter row of unequal cell counts are no"
        " table",
        "unequal-cell-counts",
        TEXT_ABOVE_TABLE,
    ),
    (
        BODY_005,
        0,
        "A table in the content of a fenced code block is no table",
        "table-in-fenced-code",
        TEXT_ABOVE_TABLE,
    ),
    (
        BODY_005,
        0,
        "A file with no table has nothing for BODY-005 to judge",
        "no-table",
        TEXT_ABOVE_TABLE,
    ),
]
