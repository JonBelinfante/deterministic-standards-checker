# python-kind: library
"""The clauses of CLS-010, one for each statement."""

__all__ = ["CLAUSES"]

CLS_010 = "CLS-010"
ONE_BASE = "one_base"
TWO_BASES = "two_bases"

CLAUSES = [
    (
        CLS_010,
        0,
        "A class has one base.",
        ONE_BASE,
        TWO_BASES,
    ),
    (
        CLS_010,
        0,
        "Three bases fail.",
        ONE_BASE,
        "three_bases",
    ),
    (
        CLS_010,
        0,
        "Two bases and a mixin fail.",
        "a_base_and_a_mixin",
        "two_bases_and_a_mixin",
    ),
    (
        CLS_010,
        0,
        "Dotted bases are read by their last name.",
        ONE_BASE,
        "dotted_bases",
    ),
    (
        CLS_010,
        0,
        "A nested class is judged.",
        ONE_BASE,
        "a_nested_class",
    ),
    (
        CLS_010,
        0,
        "`ABC` may be a second base.",
        "a_base_and_abc",
        TWO_BASES,
    ),
    (
        CLS_010,
        0,
        "`Protocol` may be a second base.",
        "a_base_and_a_protocol",
        TWO_BASES,
    ),
    (
        CLS_010,
        0,
        "A mixin may be a second base.",
        "a_base_and_a_mixin",
        TWO_BASES,
    ),
    (
        CLS_010,
        0,
        "Mixins only are allowed.",
        "two_mixins",
        TWO_BASES,
    ),
    (
        CLS_010,
        0,
        "A keyword is not a base.",
        "a_keyword_is_not_a_base",
        TWO_BASES,
    ),
    (
        CLS_010,
        0,
        "A class with no base is allowed.",
        "no_bases",
        TWO_BASES,
    ),
]
