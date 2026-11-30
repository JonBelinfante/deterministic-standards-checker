# python-kind: library
"""The clauses of IMP-003, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "IMP-003",
        0,
        "An import at the top is allowed.",
        "imports_at_the_top",
        "in_a_function",
    ),
    (
        "IMP-003",
        0,
        "An import in a function fails.",
        "imports_at_the_top",
        "in_a_function",
    ),
    (
        "IMP-003",
        0,
        "A `from` import in a function fails.",
        "imports_at_the_top",
        "a_from_import_in_a_function",
    ),
    (
        "IMP-003",
        0,
        "An import in a class fails.",
        "imports_at_the_top",
        "in_a_class",
    ),
    (
        "IMP-003",
        0,
        "An import in a `try` fails.",
        "imports_at_the_top",
        "in_a_try",
    ),
    (
        "IMP-003",
        0,
        "An import in an `if` fails.",
        "imports_at_the_top",
        "in_an_if",
    ),
    (
        "IMP-003",
        0,
        "An import in an `else` fails.",
        "imports_at_the_top",
        "in_an_else",
    ),
    (
        "IMP-003",
        0,
        "An import in a loop fails.",
        "imports_at_the_top",
        "in_a_loop",
    ),
    (
        "IMP-003",
        0,
        "An import in a `with` fails.",
        "imports_at_the_top",
        "in_a_with",
    ),
    (
        "IMP-003",
        0,
        "An import after an assignment fails.",
        "imports_at_the_top",
        "after_an_assignment",
    ),
    (
        "IMP-003",
        0,
        "An import after a function fails.",
        "imports_at_the_top",
        "after_a_function",
    ),
    (
        "IMP-003",
        0,
        "An import after a call fails.",
        "imports_at_the_top",
        "after_a_call",
    ),
    (
        "IMP-003",
        0,
        "A type-checking block at the top is allowed.",
        "a_type_checking_block_at_the_top",
        "in_a_type_checking_block_after_code",
    ),
    (
        "IMP-003",
        0,
        "A type-checking block after code fails.",
        "a_type_checking_block_at_the_top",
        "in_a_type_checking_block_after_code",
    ),
    (
        "IMP-003",
        0,
        "An `if` that is not for type checking fails.",
        "imports_at_the_top",
        "in_an_if_that_is_not_type_checking",
    ),
    (
        "IMP-003",
        0,
        "A file with no import is allowed.",
        "no_imports",
        "in_a_function",
    ),
]
