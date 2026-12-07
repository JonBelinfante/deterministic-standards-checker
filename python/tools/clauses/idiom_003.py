# python-kind: library
"""The clauses of IDIOM-003, one for each statement."""

__all__ = ["CLAUSES"]

IDIOM_003 = "IDIOM-003"
PATHLIB = "pathlib"
A_CALL = "a_call"

CLAUSES = [
    (
        IDIOM_003,
        0,
        "A `pathlib` path is allowed.",
        PATHLIB,
        A_CALL,
    ),
    (
        IDIOM_003,
        0,
        "Another `os` function is allowed.",
        "os_without_path",
        A_CALL,
    ),
    (
        IDIOM_003,
        0,
        "A `path` attribute of another name is allowed.",
        "a_path_attribute_of_another_name",
        A_CALL,
    ),
    (
        IDIOM_003,
        0,
        "An import of another `os` name is allowed.",
        "another_os_import",
        "from_os_import_path",
    ),
    (
        IDIOM_003,
        0,
        "A call of `os.path.join` fails.",
        PATHLIB,
        A_CALL,
    ),
    (
        IDIOM_003,
        0,
        "`import os.path` fails.",
        PATHLIB,
        "import_os_path",
    ),
    (
        IDIOM_003,
        0,
        "`from os.path import` fails.",
        PATHLIB,
        "from_os_path",
    ),
    (
        IDIOM_003,
        0,
        "`from os import path` fails.",
        PATHLIB,
        "from_os_import_path",
    ),
    (
        IDIOM_003,
        0,
        "A bare `os.path` fails.",
        PATHLIB,
        "a_name_that_is_not_called",
    ),
]
