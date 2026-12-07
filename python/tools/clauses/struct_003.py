# python-kind: library
"""The clauses of STRUCT-003, one for each statement."""

__all__ = ["CLAUSES"]

STRUCT_003 = "STRUCT-003"
SYS_EXIT = "sys_exit"

CLAUSES = [
    (
        STRUCT_003,
        0,
        "A script defines `main` once at module level.",
        SYS_EXIT,
        "no_main",
    ),
    (
        STRUCT_003,
        0,
        "A script does not define `main` twice.",
        SYS_EXIT,
        "two_mains",
    ),
    (
        STRUCT_003,
        0,
        "A script ends with a `__main__` guard.",
        SYS_EXIT,
        "no_guard",
    ),
    (
        STRUCT_003,
        0,
        "Nothing follows the guard.",
        SYS_EXIT,
        "code_after_the_guard",
    ),
    (
        STRUCT_003,
        0,
        "The guard may raise `SystemExit(main())`.",
        "raise_system_exit",
        "main_called_bare",
    ),
    (
        STRUCT_003,
        0,
        (
            "The guard exits with the result of `main()`, not a "
            "number."
        ),
        SYS_EXIT,
        "exit_with_a_number",
    ),
    (
        STRUCT_003,
        0,
        "The guard uses `sys.exit`, not the built-in `exit`.",
        SYS_EXIT,
        "exit_without_sys",
    ),
    (
        STRUCT_003,
        0,
        "The guard holds one statement.",
        SYS_EXIT,
        "two_statements_in_the_guard",
    ),
    (
        STRUCT_003,
        0,
        "The guard is written `__name__ == \"__main__\"`.",
        SYS_EXIT,
        "reversed_comparison",
    ),
    (
        STRUCT_003,
        0,
        "The guard has no `else`.",
        SYS_EXIT,
        "guard_with_else",
    ),
    (
        STRUCT_003,
        0,
        "`main` is called with no arguments.",
        SYS_EXIT,
        "main_with_arguments",
    ),
    (
        STRUCT_003,
        0,
        "A library is not judged by this rule.",
        "a_library_is_not_judged",
        "no_guard",
    ),
]
