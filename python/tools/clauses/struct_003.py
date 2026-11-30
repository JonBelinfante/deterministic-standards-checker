# python-kind: library
"""The clauses of STRUCT-003, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "STRUCT-003",
        0,
        "A script defines `main` once at module level.",
        "sys_exit",
        "no_main",
    ),
    (
        "STRUCT-003",
        0,
        "A script does not define `main` twice.",
        "sys_exit",
        "two_mains",
    ),
    (
        "STRUCT-003",
        0,
        "A script ends with a `__main__` guard.",
        "sys_exit",
        "no_guard",
    ),
    (
        "STRUCT-003",
        0,
        "Nothing follows the guard.",
        "sys_exit",
        "code_after_the_guard",
    ),
    (
        "STRUCT-003",
        0,
        "The guard may raise `SystemExit(main())`.",
        "raise_system_exit",
        "main_called_bare",
    ),
    (
        "STRUCT-003",
        0,
        (
            "The guard exits with the result of `main()`, not a "
            "number."
        ),
        "sys_exit",
        "exit_with_a_number",
    ),
    (
        "STRUCT-003",
        0,
        "The guard uses `sys.exit`, not the built-in `exit`.",
        "sys_exit",
        "exit_without_sys",
    ),
    (
        "STRUCT-003",
        0,
        "The guard holds one statement.",
        "sys_exit",
        "two_statements_in_the_guard",
    ),
    (
        "STRUCT-003",
        0,
        "The guard is written `__name__ == \"__main__\"`.",
        "sys_exit",
        "reversed_comparison",
    ),
    (
        "STRUCT-003",
        0,
        "The guard has no `else`.",
        "sys_exit",
        "guard_with_else",
    ),
    (
        "STRUCT-003",
        0,
        "`main` is called with no arguments.",
        "sys_exit",
        "main_with_arguments",
    ),
    (
        "STRUCT-003",
        0,
        "A library is not judged by this rule.",
        "a_library_is_not_judged",
        "no_guard",
    ),
]
