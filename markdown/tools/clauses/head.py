# python-kind: library
"""Clauses for the HEAD rules.

HEAD clauses (standard section 4): (rule, 0, what the clause says,
pass case, fail case).
"""

__all__ = ["CLAUSES"]

HEAD_001 = "HEAD-001"
HEAD_002 = "HEAD-002"
HEAD_003 = "HEAD-003"
HEAD_004 = "HEAD-004"

FENCED_HASH = "A # line inside a fenced code block is not a heading"

CLAUSES = [
    (
        HEAD_001,
        0,
        "The first block of the file is a level-1 heading",
        "title-first",
        "paragraph-first",
    ),
    (
        HEAD_001,
        0,
        "A heading of level 2 or deeper as the first block fails",
        "title-then-sections",
        "level-2-first",
    ),
    (HEAD_001, 0, "An empty file fails", "title-only", "empty-file"),
    (
        HEAD_001,
        0,
        "A file of blank lines only fails; blank lines before the "
        "title are not a block",
        "blank-lines-before-title",
        "blank-lines-only",
    ),
    (
        HEAD_001,
        0,
        "A setext heading underlined with = is a level-1 heading; "
        "one underlined with - is not",
        "setext-title",
        "setext-level-2-first",
    ),
    (
        HEAD_001,
        0,
        "An HTML comment before the title is the first block",
        "title-before-comment",
        "comment-before-title",
    ),
    (
        HEAD_001,
        0,
        "A thematic break before the title is the first block, so "
        "the title is not first",
        "title-before-rule",
        "rule-before-title",
    ),
    (
        HEAD_001,
        0,
        "Front matter before the title is not a block, so the "
        "title after it is first; an opening `---` with no closing "
        "line is a thematic break",
        "front-matter-first",
        "front-matter-not-closed",
    ),
    (
        HEAD_001,
        0,
        "A title indented by up to three spaces is a heading; "
        "four spaces make a code block",
        "title-indented-three",
        "title-indented-four",
    ),
    (
        HEAD_001,
        0,
        "The finding sits at the first block's first character, "
        "after its indentation",
        "title-indented-two",
        "paragraph-indented-two",
    ),
    (
        HEAD_001,
        0,
        "A # with no space after it starts a paragraph, not a heading",
        "title-ending-in-hash",
        "hash-without-space",
    ),
    (
        HEAD_001,
        0,
        "A block quote at the start of the file is the first "
        "block, even when it holds a level-1 heading; it is "
        "reported at 1:1",
        "title-before-quote",
        "quoted-title-first",
    ),
    (
        HEAD_001,
        0,
        "A list item at the start of the file is the first block, "
        "even when it holds a level-1 heading; it is reported at "
        "1:1",
        "title-before-list",
        "listed-title-first",
    ),
    (
        HEAD_002,
        0,
        "The file has at most one level-1 heading",
        "one-title",
        "two-titles",
    ),
    (
        HEAD_002,
        0,
        "Each level-1 heading after the first is reported; a file "
        "with none passes",
        "no-title",
        "three-titles",
    ),
    (
        HEAD_002,
        0,
        "A setext heading underlined with = is a level-1 heading",
        "setext-level-2-after-title",
        "setext-second-title",
    ),
    (
        HEAD_002,
        0,
        "A line of = directly under text makes a level-1 heading, "
        "reported at its first line; after a blank line it does "
        "not",
        "equals-after-blank",
        "equals-under-text",
    ),
    (
        HEAD_002,
        0,
        "A level-1 heading inside a block quote counts",
        "quoted-level-2",
        "quoted-second-title",
    ),
    (
        HEAD_002,
        0,
        "A level-1 heading inside a list item counts",
        "listed-level-2",
        "listed-second-title",
    ),
    (HEAD_002, 0, FENCED_HASH, "title-in-fence", "title-after-fence"),
    (
        HEAD_002,
        0,
        "A # with no space after it, or escaped, is not a heading",
        "hash-look-alikes",
        "hash-with-space",
    ),
    (
        HEAD_003,
        0,
        "Each heading after the first is at most one level deeper "
        "than the heading before it",
        "one-level-deeper",
        "skipped-level",
    ),
    (
        HEAD_003,
        0,
        "A heading may be any number of levels shallower than the "
        "heading before it",
        "back-up-levels",
        "skip-after-going-up",
    ),
    (
        HEAD_003,
        0,
        "Only the heading that skips is reported; one level "
        "deeper than a skipped heading is allowed",
        "steps-of-one",
        "skip-then-step",
    ),
    (
        HEAD_003,
        0,
        "Each skip is a separate finding",
        "steps-down-and-up",
        "two-skips",
    ),
    (
        HEAD_003,
        0,
        "The first heading may be at any level",
        "first-heading-deep",
        "first-heading-deep-then-skip",
    ),
    (
        HEAD_003,
        0,
        "A setext heading underlined with - is level 2",
        "setext-then-level-3",
        "setext-then-skip",
    ),
    (
        HEAD_003,
        0,
        "A heading inside a block quote counts",
        "quoted-step",
        "quoted-skip",
    ),
    (HEAD_003, 0, FENCED_HASH, "deep-hash-in-fence", "skip-after-fence"),
    (
        HEAD_004,
        0,
        "No two headings of the same level under the same parent "
        "heading have the same heading text",
        "distinct-siblings",
        "repeated-sibling",
    ),
    (
        HEAD_004,
        0,
        "Each repeat after the first heading of that text is reported",
        "three-distinct-siblings",
        "three-repeats",
    ),
    (
        HEAD_004,
        0,
        "Headings of the same text under different parents are "
        "allowed; a deeper heading between two siblings does not "
        "part them",
        "same-text-different-parents",
        "deeper-heading-between-siblings",
    ),
    (
        HEAD_004,
        0,
        "Headings of the same text at different levels are allowed",
        "same-text-different-level",
        "repeated-deeper-sibling",
    ),
    (
        HEAD_004,
        0,
        "The text is compared with no change of letter case",
        "differ-in-case",
        "repeated-with-case",
    ),
    (
        HEAD_004,
        0,
        "Headings with no parent heading share no parent",
        "no-parent-distinct",
        "no-parent-repeat",
    ),
    (
        HEAD_004,
        0,
        "The closing # characters of an ATX heading are not part "
        "of its text; a # inside the text is",
        "hash-inside-text",
        "closing-hashes",
    ),
    (
        HEAD_004,
        0,
        "The spaces around an ATX heading's text are removed; "
        "spaces inside it are kept",
        "inner-spaces-differ",
        "extra-space-after-hashes",
    ),
    (
        HEAD_004,
        0,
        "The text is compared exactly as written, emphasis markers included",
        "emphasis-differs",
        "repeated-emphasis",
    ),
    (
        HEAD_004,
        0,
        "A setext heading and an ATX heading of the same level "
        "are compared alike",
        "setext-distinct",
        "setext-and-atx-repeat",
    ),
    (
        HEAD_004,
        0,
        "A heading inside a block quote counts",
        "quoted-distinct",
        "quoted-repeat",
    ),
    (
        HEAD_004,
        0,
        "Trailing spaces on an inner line of a setext heading of "
        "several lines are part of its text",
        "setext-inner-trailing-spaces",
        "setext-multi-line-repeat",
    ),
    (
        HEAD_004,
        0,
        "The leading indentation of a setext heading's first line "
        "is not part of its text",
        "indented-setext-distinct",
        "indented-setext-repeat",
    ),
    (HEAD_004, 0, FENCED_HASH, "repeat-in-fence", "repeat-after-fence"),
]
