# python-kind: library
"""The clauses of LOG-004, one for each statement."""

__all__ = ["CLAUSES"]

LOG_004 = "LOG-004"
BASIC_CONFIG_IN_MAIN = "basic_config_in_main"
BASIC_CONFIG_IN_A_HELPER = "basic_config_in_a_helper"

CLAUSES = [
    (
        LOG_004,
        0,
        "`basicConfig` in `main()` is allowed.",
        BASIC_CONFIG_IN_MAIN,
        BASIC_CONFIG_IN_A_HELPER,
    ),
    (
        LOG_004,
        0,
        "A handler added in `main()` is allowed.",
        "a_handler_in_main",
        "a_handler_in_a_helper",
    ),
    (
        LOG_004,
        0,
        "A function inside `main()` is allowed.",
        "a_function_in_main",
        BASIC_CONFIG_IN_A_HELPER,
    ),
    (
        LOG_004,
        0,
        "An async `main()` is allowed.",
        "an_async_main",
        BASIC_CONFIG_IN_A_HELPER,
    ),
    (
        LOG_004,
        0,
        "Another call is allowed.",
        "another_call",
        BASIC_CONFIG_IN_A_HELPER,
    ),
    (
        LOG_004,
        0,
        "A library is not judged.",
        "a_library",
        "basic_config_at_module_level",
    ),
    (
        LOG_004,
        0,
        "`basicConfig` at module level fails.",
        BASIC_CONFIG_IN_MAIN,
        "basic_config_at_module_level",
    ),
    (
        LOG_004,
        0,
        "`basicConfig` in a helper fails.",
        BASIC_CONFIG_IN_MAIN,
        BASIC_CONFIG_IN_A_HELPER,
    ),
    (
        LOG_004,
        0,
        "A handler added in a helper fails.",
        BASIC_CONFIG_IN_MAIN,
        "a_handler_in_a_helper",
    ),
    (
        LOG_004,
        0,
        "`dictConfig` at module level fails.",
        BASIC_CONFIG_IN_MAIN,
        "dict_config_at_module_level",
    ),
    (
        LOG_004,
        0,
        "`fileConfig` in a helper fails.",
        BASIC_CONFIG_IN_MAIN,
        "file_config_in_a_helper",
    ),
    (
        LOG_004,
        0,
        "`basicConfig` in the `__main__` block fails.",
        BASIC_CONFIG_IN_MAIN,
        "basic_config_in_the_guard",
    ),
]
