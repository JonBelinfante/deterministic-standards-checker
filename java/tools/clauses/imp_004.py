# python-kind: library
"""The clauses of IMP-004, one for each statement.

The other imports come first and the static imports after them, with one
blank line between the two blocks and none inside one, and each block is
in ASCII order of the full name. A comment line between two imports is
allowed inside a block, and it is not the blank line between the blocks,
but a blank line is any line that holds only white space, one inside a
comment included. A file whose imports break this is one finding, at the
`import` keyword of the first import that is out of place (Jon's
reading, Q139): for an ordering fault, the first import that follows one
that belongs after it; for a blank-line fault, the import just after the
faulty gap.
"""

__all__ = ["CLAUSES"]

IMP_004 = "IMP-004"
TWO_BLOCKS = "two_blocks"
NO_BLANK_BETWEEN_BLOCKS = "no_blank_between_blocks"
NOT_PARSED = "not_parsed"
SPACES_BETWEEN_BLOCKS = "spaces_line_between_blocks"

OTHER_BLOCK_ONLY = "other_block_only"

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
        OTHER_BLOCK_ONLY,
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
        (
            "A static import before an ordinary one fails, at the "
            "ordinary import."
        ),
        TWO_BLOCKS,
        "static_before_ordinary",
    ),
    (
        IMP_004,
        0,
        (
            "A block out of order fails, at the import that follows "
            "one that belongs after it."
        ),
        OTHER_BLOCK_ONLY,
        "unsorted_block",
    ),
    (
        IMP_004,
        0,
        (
            "The finding is at the first import that follows one that "
            "belongs after it, not at the import that is too early."
        ),
        OTHER_BLOCK_ONLY,
        "middle_out_of_place",
    ),
    (
        IMP_004,
        0,
        "A static block out of order fails.",
        TWO_BLOCKS,
        "unsorted_static_block",
    ),
    (
        IMP_004,
        0,
        (
            "ASCII order puts an upper-case letter before a lower-case "
            "one: java.util.Map before java.util.function.Function."
        ),
        "ascii_order",
        "lower_case_first",
    ),
    (
        IMP_004,
        0,
        (
            "A name sorts before a longer name that starts with it: "
            "java.util.Map before java.util.Map.Entry."
        ),
        "prefix_order",
        "longer_name_first",
    ),
    (
        IMP_004,
        0,
        (
            "The order is of the full name, not the simple name: "
            "com.alpha.Zeta before org.zeta.Alpha."
        ),
        "full_name_order",
        "simple_name_order",
    ),
    (
        IMP_004,
        0,
        (
            "A comment line between two imports is allowed inside a "
            "block; it is not the blank line between the blocks, so a "
            "comment in its place fails, at the first static import."
        ),
        "comment_inside_block",
        "comment_instead_of_blank",
    ),
    (
        IMP_004,
        0,
        (
            "A blank line inside a block comment between two imports of "
            "one block is a blank line and fails, at the import after "
            "it; a block comment with no blank line is allowed there."
        ),
        "block_comment_inside_block",
        "blank_in_block_comment",
    ),
    (
        IMP_004,
        0,
        (
            "A blank line inside a block comment between the blocks is "
            "the one blank line between them; a block comment with no "
            "blank line in its place fails, at the first static import."
        ),
        "blank_in_comment_between_blocks",
        "block_comment_instead_of_blank",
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
    (
        IMP_004,
        0,
        (
            "A line that holds only spaces is a blank line: it is the "
            "one blank line between the blocks, and inside a block it "
            "fails, at the import after it."
        ),
        SPACES_BETWEEN_BLOCKS,
        "spaces_line_inside_block",
    ),
    (
        IMP_004,
        0,
        (
            "A line that holds only a tab is a blank line: it is the "
            "one blank line between the blocks, and inside a block it "
            "fails, at the import after it."
        ),
        "tab_line_between_blocks",
        "tab_line_inside_block",
    ),
    (
        IMP_004,
        0,
        (
            "A line that holds only spaces inside a block comment is a "
            "blank line: it is the one blank line between the blocks, "
            "and inside a block it fails, at the import after it."
        ),
        "spaces_line_in_comment_between_blocks",
        "spaces_line_in_block_comment",
    ),
    (
        IMP_004,
        0,
        (
            "An empty line and a line that holds only spaces are two "
            "blank lines: between the blocks they fail, at the first "
            "static import."
        ),
        SPACES_BETWEEN_BLOCKS,
        "empty_and_spaces_lines_between_blocks",
    ),
]
