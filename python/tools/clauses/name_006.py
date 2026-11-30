# python-kind: library
"""The clauses of NAME-006, one for each statement."""

__all__ = ["CLAUSES"]

NAME_006 = "NAME-006"
MY_MODULE = "my_module"
JSON = "json"
OS = "os"

CLAUSES = [
    (
        NAME_006,
        0,
        "A file named `json` fails.",
        MY_MODULE,
        JSON,
    ),
    (
        NAME_006,
        0,
        "A file named `random` fails.",
        MY_MODULE,
        "random",
    ),
    (
        NAME_006,
        0,
        "A file named `os` fails.",
        MY_MODULE,
        OS,
    ),
    (
        NAME_006,
        0,
        "A file named `string` fails.",
        MY_MODULE,
        "string",
    ),
    (
        NAME_006,
        0,
        "A file named `types` fails.",
        MY_MODULE,
        "types",
    ),
    (
        NAME_006,
        0,
        "A file named `typing` fails.",
        MY_MODULE,
        "typing",
    ),
    (
        NAME_006,
        0,
        "A file named `abc` fails.",
        MY_MODULE,
        "abc",
    ),
    (
        NAME_006,
        0,
        "A file named `email` fails.",
        MY_MODULE,
        "email",
    ),
    (
        NAME_006,
        0,
        "A file named `logging` fails.",
        MY_MODULE,
        "logging",
    ),
    (
        NAME_006,
        0,
        "A file named `time` fails.",
        MY_MODULE,
        "time",
    ),
    (
        NAME_006,
        0,
        "A file named `re` fails.",
        MY_MODULE,
        "re",
    ),
    (
        NAME_006,
        0,
        "A file named `sys` fails.",
        MY_MODULE,
        "sys",
    ),
    (
        NAME_006,
        0,
        "A file named `collections` fails.",
        MY_MODULE,
        "collections",
    ),
    (
        NAME_006,
        0,
        (
            "A file named after a private module of the library "
            "fails."
        ),
        MY_MODULE,
        "_thread",
    ),
    (
        NAME_006,
        0,
        "A file named `__future__` fails.",
        MY_MODULE,
        "__future__",
    ),
    (
        NAME_006,
        0,
        "A name that only contains a module name is allowed.",
        "jsonish",
        JSON,
    ),
    (
        NAME_006,
        0,
        "A name that starts like a module name is allowed.",
        "random_walk",
        "random",
    ),
    (
        NAME_006,
        0,
        "A name with the module name and more is allowed.",
        "string_utils",
        "string",
    ),
    (
        NAME_006,
        0,
        "A module that Python 3.12 removed is not in the list.",
        "imp",
        OS,
    ),
    (
        NAME_006,
        0,
        (
            "A second module that Python 3.12 removed is not in the "
            "list."
        ),
        "distutils",
        OS,
    ),
    (
        NAME_006,
        0,
        (
            "A test file named after a module and a prefix is "
            "allowed."
        ),
        "test_json",
        JSON,
    ),
    (
        NAME_006,
        0,
        (
            "The comparison is exact, so a capital letter makes "
            "another name."
        ),
        "Json",
        JSON,
    ),
]
