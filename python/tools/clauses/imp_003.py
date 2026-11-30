# python-kind: library
"""The clauses of IMP-003, one for each statement."""

__all__ = ["CLAUSES"]

IMP_003 = "IMP-003"
IMPORTS_AT_THE_TOP = "imports_at_the_top"
IN_A_FUNCTION = "in_a_function"

CLAUSES = [
    (
        IMP_003,
        0,
        "An import at the top is allowed.",
        IMPORTS_AT_THE_TOP,
        IN_A_FUNCTION,
    ),
    (
        IMP_003,
        0,
        "An import in a function fails.",
        IMPORTS_AT_THE_TOP,
        IN_A_FUNCTION,
    ),
    (
        IMP_003,
        0,
        "A `from` import in a function fails.",
        IMPORTS_AT_THE_TOP,
        "a_from_import_in_a_function",
    ),
    (
        IMP_003,
        0,
        "An import in a class fails.",
        IMPORTS_AT_THE_TOP,
        "in_a_class",
    ),
    (
        IMP_003,
        0,
        "An import in a `try` fails.",
        IMPORTS_AT_THE_TOP,
        "in_a_try",
    ),
    (
        IMP_003,
        0,
        "An import in an `if` fails.",
        IMPORTS_AT_THE_TOP,
        "in_an_if",
    ),
    (
        IMP_003,
        0,
        "An import in an `else` fails.",
        IMPORTS_AT_THE_TOP,
        "in_an_else",
    ),
    (
        IMP_003,
        0,
        "An import in a loop fails.",
        IMPORTS_AT_THE_TOP,
        "in_a_loop",
    ),
    (
        IMP_003,
        0,
        "An import in a `with` fails.",
        IMPORTS_AT_THE_TOP,
        "in_a_with",
    ),
    (
        IMP_003,
        0,
        "An import after an assignment fails.",
        IMPORTS_AT_THE_TOP,
        "after_an_assignment",
    ),
    (
        IMP_003,
        0,
        "An import after a function fails.",
        IMPORTS_AT_THE_TOP,
        "after_a_function",
    ),
    (
        IMP_003,
        0,
        "An import after a call fails.",
        IMPORTS_AT_THE_TOP,
        "after_a_call",
    ),
    (
        IMP_003,
        0,
        "A type-checking block at the top is allowed.",
        "a_type_checking_block_at_the_top",
        "in_a_type_checking_block_after_code",
    ),
    (
        IMP_003,
        0,
        "A type-checking block after code fails.",
        "a_type_checking_block_at_the_top",
        "in_a_type_checking_block_after_code",
    ),
    (
        IMP_003,
        0,
        "An `if` that is not for type checking fails.",
        IMPORTS_AT_THE_TOP,
        "in_an_if_that_is_not_type_checking",
    ),
    (
        IMP_003,
        0,
        "A file with no import is allowed.",
        "no_imports",
        IN_A_FUNCTION,
    ),
]
