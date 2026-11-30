# python-kind: library
"""The clauses of IDIOM-013, one for each statement."""

__all__ = ["CLAUSES"]

IDIOM_013 = "IDIOM-013"
STARTSWITH = "startswith"
A_START = "a_start"

CLAUSES = [
    (
        IDIOM_013,
        0,
        "`startswith` is allowed.",
        STARTSWITH,
        A_START,
    ),
    (
        IDIOM_013,
        0,
        "A slice compared to a name is allowed.",
        "a_slice_of_a_name",
        A_START,
    ),
    (
        IDIOM_013,
        0,
        "An index compared to a string is allowed.",
        "an_index_and_text",
        A_START,
    ),
    (
        IDIOM_013,
        0,
        "A slice that is not compared is allowed.",
        "a_slice_that_is_not_compared",
        A_START,
    ),
    (
        IDIOM_013,
        0,
        "An order comparison is allowed.",
        "an_order_comparison",
        A_START,
    ),
    (
        IDIOM_013,
        0,
        "A slice of the start compared to a string fails.",
        STARTSWITH,
        A_START,
    ),
    (
        IDIOM_013,
        0,
        "A slice of the end compared to a string fails.",
        STARTSWITH,
        "an_end",
    ),
    (
        IDIOM_013,
        0,
        "A slice with `!=` fails.",
        STARTSWITH,
        "not_equal",
    ),
    (
        IDIOM_013,
        0,
        "A string compared to a slice fails.",
        STARTSWITH,
        "text_first",
    ),
    (
        IDIOM_013,
        0,
        "A slice of the middle compared to a string fails.",
        STARTSWITH,
        "a_middle_slice",
    ),
]
