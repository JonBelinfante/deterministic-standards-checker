# python-kind: library
"""The clauses of DIALECT-004 and DIALECT-005.

Each clause names one passing and one failing sample in
testdata/golden/MKD-<rule>/pass/ and fail/. Boundaries and look-alikes
have clauses of their own, so that every sample is named by a clause.
"""

__all__ = ["CLAUSES"]

DIALECT_004 = "DIALECT-004"
DIALECT_005 = "DIALECT-005"

CLAUSES = [
    (
        DIALECT_004,
        0,
        "No link reference definition: every link is written "
        "inline; a definition is reported at its `[`.",
        "inline_link",
        "definition",
    ),
    (
        DIALECT_004,
        0,
        "Every image is written inline; a definition with a title "
        "is reported like any other.",
        "inline_image",
        "definition_with_title",
    ),
    (
        DIALECT_004,
        0,
        "Each definition is one finding.",
        "two_inline_links",
        "two_definitions",
    ),
    (
        DIALECT_004,
        0,
        "A definition over two lines is one finding; bracketed "
        "text with no definition is text.",
        "bracket_text_without_definition",
        "definition_title_next_line",
    ),
    (
        DIALECT_004,
        0,
        "A definition indented up to three spaces is reported at "
        "its `[`; indented four spaces it is code.",
        "definition_four_spaces",
        "definition_indented",
    ),
    (
        DIALECT_004,
        0,
        "A definition in a block quote is reported at its `[`, "
        "after the marker.",
        "block_quote_inline_link",
        "definition_in_block_quote",
    ),
    (
        DIALECT_004,
        0,
        "A definition cannot interrupt a paragraph, so such a "
        "line continues the paragraph; after a blank line it is a "
        "definition.",
        "definition_line_in_paragraph",
        "definition_after_blank_line",
    ),
    (
        DIALECT_004,
        0,
        "An escaped `[` starts no definition; a definition "
        "directly after a heading does.",
        "escaped_bracket",
        "definition_after_heading",
    ),
    (
        DIALECT_004,
        0,
        "A label with no destination is no definition; a "
        "destination on the next line makes one.",
        "no_destination",
        "definition_destination_next_line",
    ),
    (
        DIALECT_004,
        0,
        "A definition inside a fenced code block is code.",
        "definition_in_fence",
        "definition_after_fence",
    ),
    (
        DIALECT_004,
        0,
        "Only the definition is a finding: a full, collapsed or "
        "shortcut reference link or a reference image that uses "
        "it is not reported as well, and without a definition "
        "such text is not a link.",
        "reference_text_without_definition",
        "definition_with_reference_uses",
    ),
    (
        DIALECT_005,
        0,
        "No table in GitHub Flavored Markdown form; a table is "
        "one finding at the first character of its header row.",
        "list_rows",
        "table",
    ),
    (
        DIALECT_005,
        0,
        "A table is one finding however many rows it has, and "
        "each table is a finding; pipes in a paragraph are text.",
        "pipes_in_paragraph",
        "two_tables",
    ),
    (
        DIALECT_005,
        0,
        "Any line of a paragraph followed directly by a delimiter "
        "row is a header row; after a blank line there is no "
        "table.",
        "delimiter_after_blank_line",
        "table_after_paragraph_line",
    ),
    (
        DIALECT_005,
        0,
        "A delimiter row holds at least one `|`: a line of dashes "
        "alone is no delimiter row, and a table of one column is "
        "reported.",
        "no_pipe_underline",
        "single_column",
    ),
    (
        DIALECT_005,
        0,
        "Each cell of a delimiter row is one or more `-`: one `-` "
        "is enough, and a cell with none is not a delimiter cell.",
        "cell_without_dash",
        "one_dash_cells",
    ),
    (
        DIALECT_005,
        0,
        "A delimiter cell may have one `:` at either end, but not "
        "in the middle.",
        "colon_in_middle",
        "alignment_colons",
    ),
    (
        DIALECT_005,
        0,
        "A delimiter cell may have spaces around it, but not "
        "inside its dashes.",
        "space_inside_dashes",
        "spaced_cells",
    ),
    (
        DIALECT_005,
        0,
        "A delimiter cell may have tabs around it, as padding, "
        "but not inside its dashes.",
        "tab_inside_dashes",
        "tab_padded",
    ),
    (
        DIALECT_005,
        0,
        "A delimiter row has as many cells as the line before it; "
        "with a different count there is no table.",
        "cell_count_differs",
        "cell_count_equal",
    ),
    (
        DIALECT_005,
        0,
        "A `|` at the start or end of a line does not begin a "
        "cell, in the header row or in the delimiter row.",
        "outer_pipes_not_cells",
        "outer_pipes_on_delimiter_only",
    ),
    (
        DIALECT_005,
        0,
        "The line before the delimiter row must be a line of a "
        "paragraph, and a heading is not one; a header row needs "
        "no outer pipes.",
        "heading_then_delimiter",
        "table_without_outer_pipes",
    ),
    (
        DIALECT_005,
        0,
        "Lines inside a fenced code block are code, not a table.",
        "table_in_fence",
        "table_after_fence",
    ),
    (
        DIALECT_005,
        0,
        "An escaped `\\|` in the line before the delimiter row "
        "does not separate cells.",
        "escaped_pipe_count_differs",
        "escaped_pipe_table",
    ),
    (
        DIALECT_005,
        0,
        "A `\\|` inside a code span is escaped, so it does not "
        "separate cells: ``a `x \\| y` | c`` has two cells (Jon, "
        "18 December 2026).",
        "code_span_escaped_pipe_count_differs",
        "code_span_escaped_pipe_table",
    ),
    (
        DIALECT_005,
        0,
        "Any `|` directly after a backslash is escaped, whatever "
        "comes before that backslash: in `a \\\\| b | c` the first "
        "`|` does not separate cells, so the line has two cells "
        "(Jon, 18 December 2026).",
        "double_backslash_pipe_count_differs",
        "double_backslash_pipe_table",
    ),
    (
        DIALECT_005,
        0,
        "Any `|` that is not escaped separates cells, including "
        "one inside a code span: `` `a | b` | c `` has three "
        "cells, so a delimiter row of three cells makes a table "
        "and one of two does not.",
        "code_span_pipe_count_differs",
        "code_span_pipe_table",
    ),
    (
        DIALECT_005,
        0,
        "A `|` inside emphasis is any other `|`, so it separates "
        "cells: `*a | b* | c` has three cells.",
        "emphasis_pipe_count_differs",
        "emphasis_pipe_table",
    ),
    (
        DIALECT_005,
        0,
        "A table takes the rest of its paragraph, so a paragraph "
        "holds at most one finding: a second delimiter row in the "
        "same paragraph is a row of the first table; lines of "
        "pipes with no delimiter row are no table.",
        "rows_without_delimiter",
        "second_delimiter_in_paragraph",
    ),
    (
        DIALECT_005,
        0,
        "Lines are judged after their container markers: a table "
        "in a block quote is reported after the `>` marker; a "
        "blank quoted line between the rows leaves no table.",
        "block_quote_delimiter_after_blank_line",
        "table_in_block_quote",
    ),
    (
        DIALECT_005,
        0,
        "A table in a list item is reported at the first "
        "character of its header row, after the list marker.",
        "list_item_pipes",
        "table_in_list_item",
    ),
    (
        DIALECT_005,
        0,
        "A candidate row that CommonMark parses as another block, "
        "such as the list item `- | -`, is not a delimiter row.",
        "list_item_row",
        "double_dash_row",
    ),
]
