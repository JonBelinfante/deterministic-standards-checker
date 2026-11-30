# python-kind: library
"""The clauses of LOG-002, one for each statement."""

__all__ = ["CLAUSES"]

LOG_002 = "LOG-002"
A_MODULE_LOGGER = "a_module_logger"
INFO_ON_THE_ROOT = "info_on_the_root"

CLAUSES = [
    (
        LOG_002,
        0,
        "A module logger is allowed.",
        A_MODULE_LOGGER,
        INFO_ON_THE_ROOT,
    ),
    (
        LOG_002,
        0,
        "`getLogger` is allowed.",
        "get_logger",
        INFO_ON_THE_ROOT,
    ),
    (
        LOG_002,
        0,
        "`basicConfig` is allowed.",
        "basic_config",
        INFO_ON_THE_ROOT,
    ),
    (
        LOG_002,
        0,
        "A constant of `logging` is allowed.",
        "a_constant",
        INFO_ON_THE_ROOT,
    ),
    (
        LOG_002,
        0,
        "A call on `getLogger()` is allowed.",
        "the_root_logger_object",
        INFO_ON_THE_ROOT,
    ),
    (
        LOG_002,
        0,
        "A test is not judged.",
        "a_test",
        INFO_ON_THE_ROOT,
    ),
    (
        LOG_002,
        0,
        "`logging.info` fails.",
        A_MODULE_LOGGER,
        INFO_ON_THE_ROOT,
    ),
    (
        LOG_002,
        0,
        "`logging.warning` fails.",
        A_MODULE_LOGGER,
        "warning_on_the_root",
    ),
    (
        LOG_002,
        0,
        "`logging.exception` fails.",
        A_MODULE_LOGGER,
        "exception_on_the_root",
    ),
    (
        LOG_002,
        0,
        "`logging.log` fails.",
        A_MODULE_LOGGER,
        "log_on_the_root",
    ),
    (
        LOG_002,
        0,
        "`logging.error` fails.",
        A_MODULE_LOGGER,
        "error_on_the_root",
    ),
    (
        LOG_002,
        0,
        "`logging.critical` fails.",
        A_MODULE_LOGGER,
        "critical_on_the_root",
    ),
    (
        LOG_002,
        0,
        "`logging.debug` fails.",
        A_MODULE_LOGGER,
        "debug_on_the_root",
    ),
]
