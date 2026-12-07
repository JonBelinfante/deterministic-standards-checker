# python-kind: library
"""The clauses of LOG-006, one for each statement."""

__all__ = ["CLAUSES"]

LOG_006 = "LOG-006"
EXCEPTION_IN_A_HANDLER = "exception_in_a_handler"
EXCEPTION_OUTSIDE_A_HANDLER = "exception_outside_a_handler"
ERROR_IN_A_HANDLER = "error_in_a_handler"

CLAUSES = [
    (
        LOG_006,
        0,
        "`exception` in a handler is allowed.",
        EXCEPTION_IN_A_HANDLER,
        EXCEPTION_OUTSIDE_A_HANDLER,
    ),
    (
        LOG_006,
        0,
        "`error` in a handler that raises again is allowed.",
        "error_with_a_raise",
        ERROR_IN_A_HANDLER,
    ),
    (
        LOG_006,
        0,
        "`error` outside a handler is allowed.",
        "error_outside_a_handler",
        ERROR_IN_A_HANDLER,
    ),
    (
        LOG_006,
        0,
        "A handler that does not log is allowed.",
        "a_handler_that_does_not_log",
        ERROR_IN_A_HANDLER,
    ),
    (
        LOG_006,
        0,
        "A handler that calls `exception` and `error` is allowed.",
        "exception_and_error",
        ERROR_IN_A_HANDLER,
    ),
    (
        LOG_006,
        0,
        "A log call in an inner function is allowed.",
        "a_log_in_an_inner_function",
        ERROR_IN_A_HANDLER,
    ),
    (
        LOG_006,
        0,
        "`exception` in a function in a handler is allowed.",
        "exception_in_a_function_in_a_handler",
        EXCEPTION_OUTSIDE_A_HANDLER,
    ),
    (
        LOG_006,
        0,
        "A call that is not a log call is allowed.",
        "a_call_that_is_not_a_log",
        ERROR_IN_A_HANDLER,
    ),
    (
        LOG_006,
        0,
        "`exception` outside a handler fails.",
        EXCEPTION_IN_A_HANDLER,
        EXCEPTION_OUTSIDE_A_HANDLER,
    ),
    (
        LOG_006,
        0,
        "`error` in a handler that does not raise fails.",
        EXCEPTION_IN_A_HANDLER,
        ERROR_IN_A_HANDLER,
    ),
    (
        LOG_006,
        0,
        "`info` in a handler that does not raise fails.",
        EXCEPTION_IN_A_HANDLER,
        "info_in_a_handler",
    ),
    (
        LOG_006,
        0,
        "`warning` in a bare handler fails.",
        EXCEPTION_IN_A_HANDLER,
        "warning_in_a_bare_handler",
    ),
    (
        LOG_006,
        0,
        "A root logger call in a handler fails.",
        EXCEPTION_IN_A_HANDLER,
        "the_root_logger_in_a_handler",
    ),
    (
        LOG_006,
        0,
        "`exception` in the body of a `try` fails.",
        EXCEPTION_IN_A_HANDLER,
        "exception_in_the_body_of_a_try",
    ),
    (
        LOG_006,
        0,
        "An inner handler is judged on its own.",
        EXCEPTION_IN_A_HANDLER,
        "an_inner_handler_is_judged_on_its_own",
    ),
    (
        LOG_006,
        0,
        "Only the first log call of a handler is reported.",
        EXCEPTION_IN_A_HANDLER,
        "only_the_first_log_of_a_handler",
    ),
]
