# python-kind: library
"""The clauses of IO-002, one for each statement."""

__all__ = ["CLAUSES"]

IO_002 = "IO-002"
A_LIST = "a_list"
A_STRING = "a_string"

CLAUSES = [
    (
        IO_002,
        0,
        "A list is allowed.",
        A_LIST,
        A_STRING,
    ),
    (
        IO_002,
        0,
        "A name is allowed.",
        "a_name",
        A_STRING,
    ),
    (
        IO_002,
        0,
        "`shell=False` is allowed.",
        "shell_false",
        "shell_true",
    ),
    (
        IO_002,
        0,
        "A tuple is allowed.",
        "a_tuple",
        A_STRING,
    ),
    (
        IO_002,
        0,
        "A sum of lists is allowed.",
        "a_list_sum",
        "a_string_sum",
    ),
    (
        IO_002,
        0,
        "A call of another module is allowed.",
        "another_call",
        A_STRING,
    ),
    (
        IO_002,
        0,
        "A command as a string fails.",
        A_LIST,
        A_STRING,
    ),
    (
        IO_002,
        0,
        "`shell=True` fails.",
        A_LIST,
        "shell_true",
    ),
    (
        IO_002,
        0,
        "A command as an f-string fails.",
        A_LIST,
        "an_f_string",
    ),
    (
        IO_002,
        0,
        "A command as a sum of strings fails.",
        A_LIST,
        "a_string_sum",
    ),
    (
        IO_002,
        0,
        "A command with `%` fails.",
        A_LIST,
        "a_string_percent",
    ),
    (
        IO_002,
        0,
        "`getoutput` fails.",
        A_LIST,
        "get_output",
    ),
    (
        IO_002,
        0,
        "`getstatusoutput` fails.",
        A_LIST,
        "get_status_output",
    ),
    (
        IO_002,
        0,
        "`check_call` with a shell fails.",
        A_LIST,
        "check_call_with_shell",
    ),
    (
        IO_002,
        0,
        "An imported `run` fails.",
        A_LIST,
        "an_imported_run",
    ),
    (
        IO_002,
        0,
        "An alias of `subprocess` fails.",
        A_LIST,
        "an_alias",
    ),
]
