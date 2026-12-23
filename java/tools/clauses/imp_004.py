# python-kind: library
"""The clauses of IMP-004, one for each statement.

The other imports come first and the static imports after them, with
one blank line between the two blocks and none inside one, and each
block is in ASCII order of the full name. A file whose imports break
this is one finding, at the `import` keyword of the first import that
is out of place. Which import that is, when the order is wrong, is an
open reading: the clauses on the order of the blocks and the order
inside a block wait for it, and only faults of blank lines are sampled
here.
"""

__all__ = ["CLAUSES"]

IMP_004 = "IMP-004"
TWO_BLOCKS = "two_blocks"
NO_BLANK_BETWEEN_BLOCKS = "no_blank_between_blocks"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        IMP_004,
        0,
        (
            "Two sorted blocks with one blank line between them pass; "
            "no blank line between the blocks fails, at the first "
            "static import."
        ),
        TWO_BLOCKS,
        NO_BLANK_BETWEEN_BLOCKS,
    ),
    (
        IMP_004,
        0,
        (
            "Two blank lines between the blocks fail, at the first "
            "static import."
        ),
        TWO_BLOCKS,
        "two_blanks_between_blocks",
    ),
    (
        IMP_004,
        0,
        (
            "A blank line inside the block of other imports fails, at "
            "the import after it."
        ),
        TWO_BLOCKS,
        "blank_inside_other_block",
    ),
    (
        IMP_004,
        0,
        (
            "A blank line inside the block of static imports fails, at "
            "the import after it."
        ),
        TWO_BLOCKS,
        "blank_inside_static_block",
    ),
    (
        IMP_004,
        0,
        (
            "A file with other imports only has one block and needs no "
            "blank line; a blank line inside it still fails."
        ),
        "other_block_only",
        "blank_inside_other_block",
    ),
    (
        IMP_004,
        0,
        (
            "A file with static imports only has one block; a blank "
            "line inside it still fails."
        ),
        "static_block_only",
        "static_only_blank_inside",
    ),
    (
        IMP_004,
        0,
        "A single import is in order.",
        "single_import",
        NO_BLANK_BETWEEN_BLOCKS,
    ),
    (
        IMP_004,
        0,
        "A file with no imports gets no finding.",
        "no_imports",
        NO_BLANK_BETWEEN_BLOCKS,
    ),
    (
        IMP_004,
        0,
        (
            "The lines before the first import and after the last are "
            "not judged."
        ),
        "lines_around_imports",
        NO_BLANK_BETWEEN_BLOCKS,
    ),
    (
        IMP_004,
        0,
        (
            "Once per file: two faults give one finding, at the first "
            "import out of place."
        ),
        TWO_BLOCKS,
        "two_faults_one_finding",
    ),
    (
        IMP_004,
        0,
        "The rule applies to a test file.",
        TWO_BLOCKS,
        "test_kind",
    ),
    (
        IMP_004,
        0,
        "A file with no valid kind line is judged too.",
        TWO_BLOCKS,
        "no_kind_line",
    ),
    (
        IMP_004,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        NO_BLANK_BETWEEN_BLOCKS,
    ),
]
