# python-kind: library
"""The clauses of LOG-005, one for each statement."""

__all__ = ["CLAUSES"]

LOG_005 = "LOG-005"
A_LOGGER = "a_logger"
PRINT_IN_A_FUNCTION = "print_in_a_function"

CLAUSES = [
    (
        LOG_005,
        0,
        "A logger is allowed.",
        A_LOGGER,
        PRINT_IN_A_FUNCTION,
    ),
    (
        LOG_005,
        0,
        "Another function is allowed.",
        "another_function",
        PRINT_IN_A_FUNCTION,
    ),
    (
        LOG_005,
        0,
        "A method called `print` is allowed.",
        "a_method_called_print",
        PRINT_IN_A_FUNCTION,
    ),
    (
        LOG_005,
        0,
        "The name `print` with no call is allowed.",
        "a_name_alone",
        PRINT_IN_A_FUNCTION,
    ),
    (
        LOG_005,
        0,
        "A script may print.",
        "a_script",
        PRINT_IN_A_FUNCTION,
    ),
    (
        LOG_005,
        0,
        "A test may print.",
        "a_test",
        PRINT_IN_A_FUNCTION,
    ),
    (
        LOG_005,
        0,
        "`print` in a function fails.",
        A_LOGGER,
        PRINT_IN_A_FUNCTION,
    ),
    (
        LOG_005,
        0,
        "`print` at module level fails.",
        A_LOGGER,
        "print_at_module_level",
    ),
    (
        LOG_005,
        0,
        "`print` to a file fails.",
        A_LOGGER,
        "print_to_a_file",
    ),
    (
        LOG_005,
        0,
        "`print` in a method fails.",
        A_LOGGER,
        "print_in_a_method",
    ),
]
