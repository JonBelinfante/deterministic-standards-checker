# python-kind: library
"""The clauses of IDIOM-005, one for each statement.

A concatenation (`+`) of three or more string literals, of which at
least two end in `\\n`, is a finding. The standard has no row for
IDIOM-005 in "How findings are reported", so the default holds: the
finding is at the first token of the whole concatenation, which is its
first string literal, once for each concatenation (a chain of three
literals has two `+` and gives one finding). The boundary samples are
three literals with two (a fail) and with one (a pass) ending in a
newline, and two literals (a pass) against four (a fail). Jon's answer
to the reading (Q157): every operand of the chain must be a string
literal, so a chain with a variable in it is not judged.
"""

__all__ = ["CLAUSES"]

IDIOM_005 = "IDIOM-005"
TEXT_BLOCK = "text_block"
THREE_LINES = "three_lines"

TWO_NEWLINES_OF_THREE = "two_newlines_of_three"

CLAUSES = [
    (
        IDIOM_005,
        0,
        (
            "A text block passes; three literals joined by `+`, all "
            "ending in `\\n`, fail, at the first literal."
        ),
        TEXT_BLOCK,
        THREE_LINES,
    ),
    (
        IDIOM_005,
        0,
        (
            "At the limit, three literals of which two end in `\\n` "
            "fail; with only one ending in `\\n` they pass."
        ),
        "one_newline_of_three",
        TWO_NEWLINES_OF_THREE,
    ),
    (
        IDIOM_005,
        0,
        (
            "Three or more literals: two literals that both end in "
            "`\\n` pass; four literals fail."
        ),
        "two_literals_only",
        "four_literals",
    ),
    (
        IDIOM_005,
        0,
        (
            "A literal ends in `\\n` only when its last character is a "
            "newline: `\\\\n`, a backslash and an `n`, is not one."
        ),
        "escaped_backslash_then_n",
        TWO_NEWLINES_OF_THREE,
    ),
    (
        IDIOM_005,
        0,
        (
            "Only a concatenation counts: literals that are the "
            "arguments of a call are not one."
        ),
        "arguments_not_concatenated",
        THREE_LINES,
    ),
    (
        IDIOM_005,
        0,
        (
            "Every operand must be a string literal: `\"alpha\\n\" + "
            "name + \"beta\\n\" + \"gamma\\n\"` is not judged."
        ),
        "non_literal_operand",
        THREE_LINES,
    ),
    (
        IDIOM_005,
        0,
        (
            "Once for each concatenation: two concatenations are two "
            "findings, each at its own first literal."
        ),
        TEXT_BLOCK,
        "two_concatenations",
    ),
    (
        IDIOM_005,
        0,
        (
            "Only `+` joins: three literals joined by another "
            "operator (`-`), two of them ending in `\\n`, are not a "
            "concatenation."
        ),
        "non_plus_operator",
        THREE_LINES,
    ),
    (
        IDIOM_005,
        0,
        (
            "A literal that ends in an escaped backslash, `\"alpha\\\\\"`, "
            "does not end in `\\n`."
        ),
        "escaped_backslash_at_end",
        TWO_NEWLINES_OF_THREE,
    ),
    (
        IDIOM_005,
        0,
        (
            "A literal that ends in three backslashes and an `n` ends "
            "in a backslash and a newline, so it counts as a line end."
        ),
        "one_newline_of_three",
        "three_backslashes_then_n",
    ),
    (
        IDIOM_005,
        0,
        (
            "A literal that ends in four backslashes and an `n` ends in "
            "two backslashes and an `n`, so it is not a line end."
        ),
        "four_backslashes_then_n",
        "three_backslashes_then_n",
    ),
    (
        IDIOM_005,
        0,
        "A file of kind application is judged.",
        TEXT_BLOCK,
        "application_kind",
    ),
    (
        IDIOM_005,
        0,
        "A file of kind test is judged.",
        TEXT_BLOCK,
        "test_kind",
    ),
    (
        IDIOM_005,
        0,
        "A file with no valid kind line is judged too.",
        TEXT_BLOCK,
        "no_kind_line",
    ),
    (
        IDIOM_005,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        THREE_LINES,
    ),
]
