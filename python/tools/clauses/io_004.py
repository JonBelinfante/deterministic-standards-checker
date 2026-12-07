# python-kind: library
"""The clauses of IO-004, one for each statement."""

__all__ = ["CLAUSES"]

IO_004 = "IO-004"
SUBPROCESS = "subprocess"
SYSTEM = "system"

CLAUSES = [
    (
        IO_004,
        0,
        "`subprocess` is allowed.",
        SUBPROCESS,
        SYSTEM,
    ),
    (
        IO_004,
        0,
        "Another `os` function is allowed.",
        "another_os_function",
        SYSTEM,
    ),
    (
        IO_004,
        0,
        "A function of `os.path` is allowed.",
        "a_path_function",
        SYSTEM,
    ),
    (
        IO_004,
        0,
        "A method called `system` is allowed.",
        "a_method_called_system",
        SYSTEM,
    ),
    (
        IO_004,
        0,
        "`os.system` fails.",
        SUBPROCESS,
        SYSTEM,
    ),
    (
        IO_004,
        0,
        "`os.popen` fails.",
        SUBPROCESS,
        "popen",
    ),
    (
        IO_004,
        0,
        "`os.execv` fails.",
        SUBPROCESS,
        "execv",
    ),
    (
        IO_004,
        0,
        "`os.execvp` fails.",
        SUBPROCESS,
        "execvp",
    ),
    (
        IO_004,
        0,
        "`os.execl` fails.",
        SUBPROCESS,
        "execl",
    ),
    (
        IO_004,
        0,
        "An imported `system` fails.",
        SUBPROCESS,
        "an_imported_system",
    ),
    (
        IO_004,
        0,
        "An alias of `os` fails.",
        SUBPROCESS,
        "an_alias",
    ),
]
