# python-kind: library
"""The clauses of DIALECT-001 to DIALECT-003.

Each clause names one passing and one failing sample in
testdata/golden/MKD-<rule>/pass/ and fail/. Boundaries and look-alikes
have clauses of their own, so that every sample is named by a clause.
"""

__all__ = ["CLAUSES"]

DIALECT_001 = "DIALECT-001"
DIALECT_002 = "DIALECT-002"
DIALECT_003 = "DIALECT-003"
TOC_MARKERS = "toc_markers"

CLAUSES = [
    (
        DIALECT_001,
        0,
        "Every heading is an ATX heading: ATX headings of one to "
        "six `#` pass, and a setext heading among them is "
        "reported at the first character of its text.",
        "atx_one_to_six",
        "atx_and_setext",
    ),
    (
        DIALECT_001,
        0,
        "No setext heading underlined with `=`; a line of `=` "
        "after a blank line underlines nothing.",
        "equals_after_blank_line",
        "setext_equals",
    ),
    (
        DIALECT_001,
        0,
        "No setext heading underlined with `-`; a line of `-` "
        "after a blank line is a thematic break.",
        "rule_after_blank_line",
        "setext_dash",
    ),
    (
        DIALECT_001,
        0,
        "One `=` is an underline; `= =` with a space inside is "
        "not, so the paragraph goes on.",
        "equals_with_inner_space",
        "setext_single_equals",
    ),
    (
        DIALECT_001,
        0,
        "Seven `#` make no ATX heading, so the line is a "
        "paragraph; underlined, it is a setext heading.",
        "seven_hashes",
        "seven_hashes_underlined",
    ),
    (
        DIALECT_001,
        0,
        "An underline may be indented up to three spaces; with "
        "four it continues the paragraph.",
        "underline_four_spaces",
        "underline_three_spaces",
    ),
    (
        DIALECT_001,
        0,
        "An indented setext heading is reported at its first "
        "character after the indentation.",
        "atx_indented",
        "setext_indented_text",
    ),
    (
        DIALECT_001,
        0,
        "A setext heading of several lines of text is one "
        "finding, at its first line.",
        "two_line_paragraph",
        "setext_two_lines",
    ),
    (
        DIALECT_001,
        0,
        "A setext heading in a block quote is reported after the `>` marker.",
        "atx_in_block_quote",
        "setext_in_block_quote",
    ),
    (
        DIALECT_001,
        0,
        "A setext heading in a list item is reported after the list marker.",
        "atx_in_list_item",
        "setext_in_list_item",
    ),
    (
        DIALECT_001,
        0,
        "A `---` not indented into a list item is a thematic "
        "break after the list, not an underline.",
        "list_item_then_rule",
        "setext_after_list",
    ),
    (
        DIALECT_001,
        0,
        "Front matter at the top of the file, between two `---` "
        "lines, is not a heading; the same lines after a title are "
        "a setext heading.",
        "front_matter",
        "not_front_matter_after_title",
    ),
    (
        DIALECT_001,
        0,
        "An opening `---` with no closing `---` is a thematic "
        "break, so the next underlined line is a setext heading.",
        "rule_then_paragraph",
        "front_matter_not_closed",
    ),
    (
        DIALECT_001,
        0,
        "A blank line after the opening `---` means it is no "
        "front matter.",
        "front_matter",
        "blank_line_after_opening",
    ),
    (
        DIALECT_001,
        0,
        "A `#` with no space after it opens no ATX heading; "
        "underlined, the line is a setext heading.",
        "hash_without_space",
        "hash_without_space_underlined",
    ),
    (
        DIALECT_001,
        0,
        "Each setext heading is one finding.",
        "two_atx_headings",
        "two_setext",
    ),
    (
        DIALECT_001,
        0,
        "An underline inside a fenced code block is code, not a heading.",
        "underline_in_fence",
        "setext_after_fence",
    ),
    (
        DIALECT_002,
        0,
        "Every code block is fenced with backticks; an indented "
        "code block beside a backtick fence is reported.",
        "backtick_fence",
        "fenced_and_indented",
    ),
    (
        DIALECT_002,
        0,
        "Four spaces of indentation make an indented code block, "
        "reported at its first character after the indentation; "
        "three spaces do not.",
        "three_spaces",
        "four_spaces",
    ),
    (
        DIALECT_002,
        0,
        "An indented code block whose first line has six spaces "
        "is reported at column 7.",
        "six_spaces_after_paragraph",
        "six_spaces",
    ),
    (
        DIALECT_002,
        0,
        "An indented code block never interrupts a paragraph: "
        "four spaces directly after a paragraph line continue it.",
        "four_spaces_after_paragraph",
        "four_spaces_after_blank_line",
    ),
    (
        DIALECT_002,
        0,
        "Only a paragraph is protected: four spaces directly "
        "after a heading make an indented code block.",
        "three_spaces_after_heading",
        "four_spaces_after_heading",
    ),
    (
        DIALECT_002,
        0,
        "Indentation is counted beyond the container: in a list "
        "item four further spaces make a code block, and two do "
        "not.",
        "list_item_four_spaces",
        "list_item_six_spaces",
    ),
    (
        DIALECT_002,
        0,
        "In a block quote, four spaces beyond the marker and its "
        "optional space make a code block.",
        "block_quote_three_spaces",
        "block_quote_four_spaces",
    ),
    (
        DIALECT_002,
        0,
        "Indentation is as CommonMark counts it: a tab at the "
        "start of a line reaches the next tab stop of four, so it "
        "makes an indented code block.",
        "tab_after_paragraph",
        "tab_indented",
    ),
    (
        DIALECT_002,
        0,
        "One indented code block is one finding, blank lines "
        "inside it included.",
        "two_backtick_fences",
        "indented_blank_line_inside",
    ),
    (
        DIALECT_002,
        0,
        "Indented lines inside a backtick fence are its content; "
        "each separate indented code block is one finding.",
        "indented_inside_fence",
        "two_indented_blocks",
    ),
    (
        DIALECT_002,
        0,
        "No fence of tildes: three tildes open a fence, reported "
        "at its first tilde; two do not.",
        "two_tildes",
        "tilde_fence",
    ),
    (
        DIALECT_002,
        0,
        "A tilde fence indented up to three spaces is reported at "
        "its first tilde; tildes inside a backtick fence are "
        "content.",
        "tildes_inside_backtick_fence",
        "tilde_fence_indented",
    ),
    (
        DIALECT_002,
        0,
        "A tilde fence that is never closed is still a tilde fence.",
        "unclosed_backtick_fence",
        "unclosed_tilde_fence",
    ),
    (
        DIALECT_002,
        0,
        "A tilde fence in a list item is reported at its first "
        "tilde, after the list marker.",
        "list_item_backtick_fence",
        "list_item_tilde_fence",
    ),
    (
        DIALECT_003,
        0,
        "No HTML block: each HTML block is one finding at its `<`.",
        "markdown_link",
        "div_open_and_close",
    ),
    (
        DIALECT_003,
        0,
        "An HTML block is one finding however many tags it holds, "
        "up to the blank line that ends it.",
        "markdown_image",
        "html_block_many_tags",
    ),
    (
        DIALECT_003,
        0,
        "A line of one open tag alone, not interrupting a "
        "paragraph, starts an HTML block, one finding; in a "
        "fenced code block it is code.",
        "span_in_fence",
        "span_block",
    ),
    (
        DIALECT_003,
        0,
        "No inline HTML: each tag is one finding at its `<`.",
        "emphasis",
        "inline_tags",
    ),
    (
        DIALECT_003,
        0,
        "A tag at the start of a line followed by text on that "
        "line is inline HTML, so each tag is a finding; an "
        "escaped `<` opens no tag.",
        "escaped_span",
        "span_inline_at_start",
    ),
    (
        DIALECT_003,
        0,
        "A line starting with `<div>` is an HTML block even with "
        "text after the tag, so one finding; in a code span it is "
        "code.",
        "div_in_code_span",
        "div_with_text",
    ),
    (
        DIALECT_003,
        0,
        "HTML comments included: a comment block is one finding; "
        "in a fenced code block it is code.",
        "comment_in_fence",
        "comment_block",
    ),
    (
        DIALECT_003,
        0,
        "An inline HTML comment is one finding at its `<`; in a "
        "code span it is code.",
        "comment_in_code_span",
        "comment_inline",
    ),
    (
        DIALECT_003,
        0,
        "The two table-of-contents markers, `<!-- toc -->` and "
        "`<!-- tocstop -->`, each alone on a line, are not HTML; any "
        "other spelling of the comment is.",
        TOC_MARKERS,
        "toc_marker_changed",
    ),
    (
        DIALECT_003,
        0,
        "The markers of a generated table of rules, "
        "`<!-- rules:begin NAME -->` and `<!-- rules:end NAME -->`, "
        "each alone on a line, are not HTML when NAME is capital "
        "letters and hyphens; a lower-case name is.",
        "rules_markers",
        "rules_marker_lower_case",
    ),
    (
        DIALECT_003,
        0,
        "A rules marker with no name, or with a name of two words, "
        "is an HTML block.",
        "rules_markers",
        "rules_marker_without_name",
    ),
    (
        DIALECT_003,
        0,
        "A rules marker with text beside it is HTML.",
        "rules_markers",
        "rules_marker_with_text",
    ),
    (
        DIALECT_003,
        0,
        "A marker with other text on its line is an HTML block.",
        TOC_MARKERS,
        "toc_marker_with_text",
    ),
    (
        DIALECT_003,
        0,
        "A marker inside a paragraph is inline HTML.",
        TOC_MARKERS,
        "toc_marker_inline",
    ),
    (
        DIALECT_003,
        0,
        "A marker indented by a space is an HTML block.",
        TOC_MARKERS,
        "toc_marker_indented",
    ),
    (
        DIALECT_003,
        0,
        "An autolink such as `<https://example.com>` is not HTML; "
        "a tag beside it is.",
        "autolink",
        "tag_beside_autolink",
    ),
    (
        DIALECT_003,
        0,
        "An email autolink such as `<me@example.com>` is not "
        "HTML; an `<a>` link to the address is.",
        "email_autolink",
        "mailto_html_link",
    ),
    (
        DIALECT_003,
        0,
        "An entity such as `&amp;` is not HTML; a `<br>` tag is.",
        "entities",
        "line_break_tag",
    ),
    (
        DIALECT_003,
        0,
        "A `<` followed by a space opens no tag; a tag later on "
        "the line is still reported.",
        "less_than",
        "less_than_then_tag",
    ),
    (
        DIALECT_003,
        0,
        "HTML in a block quote is reported at its `<`, after the marker.",
        "block_quote_text",
        "comment_in_block_quote",
    ),
    (
        DIALECT_003,
        0,
        "A tag indented four spaces is an indented code block, "
        "not HTML; indented three spaces it is an HTML block.",
        "indented_tag",
        "three_spaces_tag",
    ),
]
