# python-kind: library
"""The clauses of ERR-008, one for each statement."""

__all__ = ["CLAUSES"]

ERR_008 = "ERR-008"
EXIT_IN_MAIN = "exit_in_main"
EXIT_IN_A_HELPER = "exit_in_a_helper"
SYSTEM_EXIT_IN_A_HELPER = "system_exit_in_a_helper"

CLAUSES = [
    (
        ERR_008,
        0,
        "`sys.exit` in `main()` is allowed.",
        EXIT_IN_MAIN,
        EXIT_IN_A_HELPER,
    ),
    (
        ERR_008,
        0,
        "`sys.exit` in the `__main__` block is allowed.",
        "exit_in_the_guard",
        EXIT_IN_A_HELPER,
    ),
    (
        ERR_008,
        0,
        "`raise SystemExit` in the `__main__` block is allowed.",
        "system_exit_in_the_guard",
        SYSTEM_EXIT_IN_A_HELPER,
    ),
    (
        ERR_008,
        0,
        "An exit in a function in `main()` is allowed.",
        "exit_in_a_function_in_main",
        EXIT_IN_A_HELPER,
    ),
    (
        ERR_008,
        0,
        "An exit in a method called `main` is allowed.",
        "exit_in_a_method_called_main",
        "exit_in_a_method",
    ),
    (
        ERR_008,
        0,
        "An exit in an async `main()` is allowed.",
        "exit_in_an_async_main",
        EXIT_IN_A_HELPER,
    ),
    (
        ERR_008,
        0,
        "An `exit` method of another name is allowed.",
        "another_exit",
        EXIT_IN_A_HELPER,
    ),
    (
        ERR_008,
        0,
        "A raise of another exception is allowed.",
        "another_exception",
        SYSTEM_EXIT_IN_A_HELPER,
    ),
    (
        ERR_008,
        0,
        "A bare `raise` is allowed.",
        "a_bare_raise",
        SYSTEM_EXIT_IN_A_HELPER,
    ),
    (
        ERR_008,
        0,
        "`sys.exit` in a helper fails.",
        EXIT_IN_MAIN,
        EXIT_IN_A_HELPER,
    ),
    (
        ERR_008,
        0,
        "`raise SystemExit` in a helper fails.",
        EXIT_IN_MAIN,
        SYSTEM_EXIT_IN_A_HELPER,
    ),
    (
        ERR_008,
        0,
        "`raise SystemExit(1)` in a helper fails.",
        EXIT_IN_MAIN,
        "system_exit_with_a_code",
    ),
    (
        ERR_008,
        0,
        "`sys.exit` at module level fails.",
        EXIT_IN_MAIN,
        "exit_at_module_level",
    ),
    (
        ERR_008,
        0,
        "`sys.exit` in a method fails.",
        EXIT_IN_MAIN,
        "exit_in_a_method",
    ),
    (
        ERR_008,
        0,
        "`sys.exit` in the `else` of the guard fails.",
        EXIT_IN_MAIN,
        "exit_in_the_else_of_the_guard",
    ),
    (
        ERR_008,
        0,
        "`sys.exit` in an expression fails.",
        EXIT_IN_MAIN,
        "exit_in_an_expression",
    ),
]
