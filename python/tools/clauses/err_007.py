# python-kind: library
"""The clauses of ERR-007, one for each statement."""

__all__ = ["CLAUSES"]

ERR_007 = "ERR-007"
FROM_EXCEPTION = "from_exception"
FROM_BASE_EXCEPTION = "from_base_exception"

CLAUSES = [
    (
        ERR_007,
        0,
        "A class that derives from `Exception` is allowed.",
        FROM_EXCEPTION,
        FROM_BASE_EXCEPTION,
    ),
    (
        ERR_007,
        0,
        "A class that derives from a subclass is allowed.",
        "from_a_subclass",
        FROM_BASE_EXCEPTION,
    ),
    (
        ERR_007,
        0,
        "A class with no base is allowed.",
        "no_base",
        FROM_BASE_EXCEPTION,
    ),
    (
        ERR_007,
        0,
        (
            "A class that derives from `KeyboardInterrupt` is "
            "allowed."
        ),
        "from_keyboard_interrupt",
        FROM_BASE_EXCEPTION,
    ),
    (
        ERR_007,
        0,
        "A class that derives from `BaseException` fails.",
        FROM_EXCEPTION,
        FROM_BASE_EXCEPTION,
    ),
    (
        ERR_007,
        0,
        (
            "A class that derives from `builtins.BaseException` "
            "fails."
        ),
        FROM_EXCEPTION,
        "from_a_qualified_name",
    ),
    (
        ERR_007,
        0,
        "A class with `BaseException` among two bases fails.",
        FROM_EXCEPTION,
        "from_two_bases",
    ),
    (
        ERR_007,
        0,
        "A nested class is judged.",
        FROM_EXCEPTION,
        "a_nested_class",
    ),
]
