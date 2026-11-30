# python-kind: library
"""The clauses of IDIOM-003, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "IDIOM-003",
        0,
        "A `pathlib` path is allowed.",
        "pathlib",
        "a_call",
    ),
    (
        "IDIOM-003",
        0,
        "Another `os` function is allowed.",
        "os_without_path",
        "a_call",
    ),
    (
        "IDIOM-003",
        0,
        "A `path` attribute of another name is allowed.",
        "a_path_attribute_of_another_name",
        "a_call",
    ),
    (
        "IDIOM-003",
        0,
        "An import of another `os` name is allowed.",
        "another_os_import",
        "from_os_import_path",
    ),
    (
        "IDIOM-003",
        0,
        "A call of `os.path.join` fails.",
        "pathlib",
        "a_call",
    ),
    (
        "IDIOM-003",
        0,
        "`import os.path` fails.",
        "pathlib",
        "import_os_path",
    ),
    (
        "IDIOM-003",
        0,
        "`from os.path import` fails.",
        "pathlib",
        "from_os_path",
    ),
    (
        "IDIOM-003",
        0,
        "`from os import path` fails.",
        "pathlib",
        "from_os_import_path",
    ),
    (
        "IDIOM-003",
        0,
        "A bare `os.path` fails.",
        "pathlib",
        "a_name_that_is_not_called",
    ),
]
