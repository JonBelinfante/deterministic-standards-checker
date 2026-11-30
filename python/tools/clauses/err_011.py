# python-kind: library
"""The clauses of ERR-011, one for each statement."""

__all__ = ["CLAUSES"]

ERR_011 = "ERR-011"
A_RAISE = "a_raise"
A_BUILT_ERROR = "a_built_error"

CLAUSES = [
    (
        ERR_011,
        0,
        "A raised exception is allowed.",
        A_RAISE,
        A_BUILT_ERROR,
    ),
    (
        ERR_011,
        0,
        "An exception that is assigned is allowed.",
        "an_assignment",
        A_BUILT_ERROR,
    ),
    (
        ERR_011,
        0,
        "An exception that is returned is allowed.",
        "a_return",
        A_BUILT_ERROR,
    ),
    (
        ERR_011,
        0,
        "A call of another name is allowed.",
        "another_call",
        A_BUILT_ERROR,
    ),
    (
        ERR_011,
        0,
        "A method called `error` is allowed.",
        "a_method_called_error",
        A_BUILT_ERROR,
    ),
    (
        ERR_011,
        0,
        "A name with no call is allowed.",
        "a_name_alone",
        A_BUILT_ERROR,
    ),
    (
        ERR_011,
        0,
        "A built `Error` fails.",
        A_RAISE,
        A_BUILT_ERROR,
    ),
    (
        ERR_011,
        0,
        "A built `KeyboardInterrupt` fails.",
        A_RAISE,
        "a_built_keyboard_interrupt",
    ),
    (
        ERR_011,
        0,
        "A built qualified error fails.",
        A_RAISE,
        "a_qualified_error",
    ),
    (
        ERR_011,
        0,
        "A built warning fails.",
        A_RAISE,
        "a_built_warning",
    ),
    (
        ERR_011,
        0,
        "A built `Exception` class fails.",
        A_RAISE,
        "a_built_exception",
    ),
    (
        ERR_011,
        0,
        "A built `ExceptionGroup` fails.",
        A_RAISE,
        "a_built_exception_group",
    ),
]
