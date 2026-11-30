# python-kind: library
"""The clauses of ERR-010, one for each statement."""

__all__ = ["CLAUSES"]

ERR_010 = "ERR-010"
A_SPECIFIC_CLASS = "a_specific_class"
EXCEPTION_WITH_A_CALL = "exception_with_a_call"

CLAUSES = [
    (
        ERR_010,
        0,
        "A specific class is allowed.",
        A_SPECIFIC_CLASS,
        EXCEPTION_WITH_A_CALL,
    ),
    (
        ERR_010,
        0,
        "A bare `raise` is allowed.",
        "a_bare_raise",
        EXCEPTION_WITH_A_CALL,
    ),
    (
        ERR_010,
        0,
        "A raise of a name is allowed.",
        "a_name",
        EXCEPTION_WITH_A_CALL,
    ),
    (
        ERR_010,
        0,
        "A class of another module is allowed.",
        "a_qualified_class_of_another_module",
        EXCEPTION_WITH_A_CALL,
    ),
    (
        ERR_010,
        0,
        "A custom exception is allowed.",
        "a_custom_exception",
        EXCEPTION_WITH_A_CALL,
    ),
    (
        ERR_010,
        0,
        "A call of an attribute is allowed.",
        "a_call_of_an_attribute",
        EXCEPTION_WITH_A_CALL,
    ),
    (
        ERR_010,
        0,
        "`raise Exception(...)` fails.",
        A_SPECIFIC_CLASS,
        EXCEPTION_WITH_A_CALL,
    ),
    (
        ERR_010,
        0,
        "`raise Exception` fails.",
        A_SPECIFIC_CLASS,
        "exception_with_no_call",
    ),
    (
        ERR_010,
        0,
        "`raise BaseException(...)` fails.",
        A_SPECIFIC_CLASS,
        "base_exception",
    ),
    (
        ERR_010,
        0,
        "`raise builtins.Exception(...)` fails.",
        A_SPECIFIC_CLASS,
        "a_qualified_builtin",
    ),
    (
        ERR_010,
        0,
        "A raise of `Exception` with `from` fails.",
        A_SPECIFIC_CLASS,
        "raise_from",
    ),
]
