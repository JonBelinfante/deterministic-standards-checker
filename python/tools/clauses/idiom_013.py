# python-kind: library
"""The clauses of IDIOM-013, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "IDIOM-013",
        0,
        "`startswith` is allowed.",
        "startswith",
        "a_start",
    ),
    (
        "IDIOM-013",
        0,
        "A slice compared to a name is allowed.",
        "a_slice_of_a_name",
        "a_start",
    ),
    (
        "IDIOM-013",
        0,
        "An index compared to a string is allowed.",
        "an_index_and_text",
        "a_start",
    ),
    (
        "IDIOM-013",
        0,
        "A slice that is not compared is allowed.",
        "a_slice_that_is_not_compared",
        "a_start",
    ),
    (
        "IDIOM-013",
        0,
        "An order comparison is allowed.",
        "an_order_comparison",
        "a_start",
    ),
    (
        "IDIOM-013",
        0,
        "A slice of the start compared to a string fails.",
        "startswith",
        "a_start",
    ),
    (
        "IDIOM-013",
        0,
        "A slice of the end compared to a string fails.",
        "startswith",
        "an_end",
    ),
    (
        "IDIOM-013",
        0,
        "A slice with `!=` fails.",
        "startswith",
        "not_equal",
    ),
    (
        "IDIOM-013",
        0,
        "A string compared to a slice fails.",
        "startswith",
        "text_first",
    ),
    (
        "IDIOM-013",
        0,
        "A slice of the middle compared to a string fails.",
        "startswith",
        "a_middle_slice",
    ),
]
