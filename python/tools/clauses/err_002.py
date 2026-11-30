# python-kind: library
"""The clauses of ERR-002, one for each statement."""

__all__ = ["CLAUSES"]

ERR_002 = "ERR-002"
EXCEPTION_WITH_NO_RAISE = "exception_with_no_raise"
A_BARE_RAISE = "a_bare_raise"

CLAUSES = [
    (
        ERR_002,
        0,
        "A specific exception is allowed.",
        "a_specific_exception",
        EXCEPTION_WITH_NO_RAISE,
    ),
    (
        ERR_002,
        0,
        "A broad handler that raises again is allowed.",
        A_BARE_RAISE,
        EXCEPTION_WITH_NO_RAISE,
    ),
    (
        ERR_002,
        0,
        (
            "A broad handler that raises another exception is "
            "allowed."
        ),
        "a_raise_from",
        EXCEPTION_WITH_NO_RAISE,
    ),
    (
        ERR_002,
        0,
        "A `BaseException` handler that raises is allowed.",
        "a_base_exception_that_raises",
        "base_exception_with_no_raise",
    ),
    (
        ERR_002,
        0,
        "A bare `except:` is left to ERR-001.",
        "a_bare_except",
        EXCEPTION_WITH_NO_RAISE,
    ),
    (
        ERR_002,
        0,
        "A script is not judged.",
        "a_script",
        EXCEPTION_WITH_NO_RAISE,
    ),
    (
        ERR_002,
        0,
        "`except Exception` with no raise fails.",
        A_BARE_RAISE,
        EXCEPTION_WITH_NO_RAISE,
    ),
    (
        ERR_002,
        0,
        "`except BaseException` with no raise fails.",
        A_BARE_RAISE,
        "base_exception_with_no_raise",
    ),
    (
        ERR_002,
        0,
        "A tuple that holds `Exception` fails.",
        A_BARE_RAISE,
        "a_tuple_with_exception",
    ),
    (
        ERR_002,
        0,
        "A qualified `builtins.Exception` fails.",
        A_BARE_RAISE,
        "a_qualified_name",
    ),
    (
        ERR_002,
        0,
        "A raise in an inner handler does not count.",
        A_BARE_RAISE,
        "a_raise_in_an_inner_handler",
    ),
    (
        ERR_002,
        0,
        "A raise in an inner function does not count.",
        A_BARE_RAISE,
        "a_raise_in_an_inner_function",
    ),
]
