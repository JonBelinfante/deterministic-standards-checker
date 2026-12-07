# python-kind: library
"""The clauses of LOG-001, one for each statement."""

__all__ = ["CLAUSES"]

LOG_001 = "LOG-001"
A_DEFINED_LOGGER = "a_defined_logger"
NO_LOGGER = "no_logger"

CLAUSES = [
    (
        LOG_001,
        0,
        "A module with its logger is allowed.",
        A_DEFINED_LOGGER,
        NO_LOGGER,
    ),
    (
        LOG_001,
        0,
        "A logger with an annotation is allowed.",
        "an_annotated_logger",
        NO_LOGGER,
    ),
    (
        LOG_001,
        0,
        "A module that does not log is allowed.",
        "a_module_that_does_not_log",
        NO_LOGGER,
    ),
    (
        LOG_001,
        0,
        "A method called `info` on another name is allowed.",
        "a_method_called_info",
        NO_LOGGER,
    ),
    (
        LOG_001,
        0,
        "A logger of another name is not judged.",
        "another_name",
        NO_LOGGER,
    ),
    (
        LOG_001,
        0,
        "A test is not judged.",
        "a_test_with_no_logger",
        NO_LOGGER,
    ),
    (
        LOG_001,
        0,
        "A module that logs with no logger fails.",
        A_DEFINED_LOGGER,
        NO_LOGGER,
    ),
    (
        LOG_001,
        0,
        "A logger named by a string fails.",
        A_DEFINED_LOGGER,
        "a_name_that_is_not_the_module",
    ),
    (
        LOG_001,
        0,
        "A logger made in a function fails.",
        A_DEFINED_LOGGER,
        "a_logger_in_a_function",
    ),
    (
        LOG_001,
        0,
        "A logger from an imported `getLogger` fails.",
        A_DEFINED_LOGGER,
        "a_logger_from_an_imported_name",
    ),
    (
        LOG_001,
        0,
        "A logger with two targets fails.",
        A_DEFINED_LOGGER,
        "two_targets",
    ),
    (
        LOG_001,
        0,
        "A logger with a keyword fails.",
        A_DEFINED_LOGGER,
        "a_logger_with_keywords",
    ),
    (
        LOG_001,
        0,
        "An annotation with no value fails.",
        A_DEFINED_LOGGER,
        "an_annotation_with_no_value",
    ),
    (
        LOG_001,
        0,
        "Only the first call is reported.",
        A_DEFINED_LOGGER,
        "only_the_first_call",
    ),
]
