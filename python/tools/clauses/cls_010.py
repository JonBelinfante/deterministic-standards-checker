# python-kind: library
"""The clauses of CLS-010, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "CLS-010",
        0,
        "A class has one base.",
        "one_base",
        "two_bases",
    ),
    (
        "CLS-010",
        0,
        "Three bases fail.",
        "one_base",
        "three_bases",
    ),
    (
        "CLS-010",
        0,
        "Two bases and a mixin fail.",
        "a_base_and_a_mixin",
        "two_bases_and_a_mixin",
    ),
    (
        "CLS-010",
        0,
        "Dotted bases are read by their last name.",
        "one_base",
        "dotted_bases",
    ),
    (
        "CLS-010",
        0,
        "A nested class is judged.",
        "one_base",
        "a_nested_class",
    ),
    (
        "CLS-010",
        0,
        "`ABC` may be a second base.",
        "a_base_and_abc",
        "two_bases",
    ),
    (
        "CLS-010",
        0,
        "`Protocol` may be a second base.",
        "a_base_and_a_protocol",
        "two_bases",
    ),
    (
        "CLS-010",
        0,
        "A mixin may be a second base.",
        "a_base_and_a_mixin",
        "two_bases",
    ),
    (
        "CLS-010",
        0,
        "Mixins only are allowed.",
        "two_mixins",
        "two_bases",
    ),
    (
        "CLS-010",
        0,
        "A keyword is not a base.",
        "a_keyword_is_not_a_base",
        "two_bases",
    ),
    (
        "CLS-010",
        0,
        "A class with no base is allowed.",
        "no_bases",
        "two_bases",
    ),
]
