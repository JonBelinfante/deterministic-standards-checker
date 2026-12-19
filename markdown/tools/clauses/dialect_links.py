# python-kind: library
"""The clauses of DIALECT-004.

Each clause names one passing and one failing sample in
testdata/golden/MKD-<rule>/pass/ and fail/. Boundaries and look-alikes
have clauses of their own, so that every sample is named by a clause.
"""

__all__ = ["CLAUSES"]

DIALECT_004 = "DIALECT-004"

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
]
