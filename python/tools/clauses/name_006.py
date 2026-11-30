# python-kind: library
"""The clauses of NAME-006, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "NAME-006",
        0,
        "A file named `json` fails.",
        "my_module",
        "json",
    ),
    (
        "NAME-006",
        0,
        "A file named `random` fails.",
        "my_module",
        "random",
    ),
    (
        "NAME-006",
        0,
        "A file named `os` fails.",
        "my_module",
        "os",
    ),
    (
        "NAME-006",
        0,
        "A file named `string` fails.",
        "my_module",
        "string",
    ),
    (
        "NAME-006",
        0,
        "A file named `types` fails.",
        "my_module",
        "types",
    ),
    (
        "NAME-006",
        0,
        "A file named `typing` fails.",
        "my_module",
        "typing",
    ),
    (
        "NAME-006",
        0,
        "A file named `abc` fails.",
        "my_module",
        "abc",
    ),
    (
        "NAME-006",
        0,
        "A file named `email` fails.",
        "my_module",
        "email",
    ),
    (
        "NAME-006",
        0,
        "A file named `logging` fails.",
        "my_module",
        "logging",
    ),
    (
        "NAME-006",
        0,
        "A file named `time` fails.",
        "my_module",
        "time",
    ),
    (
        "NAME-006",
        0,
        "A file named `re` fails.",
        "my_module",
        "re",
    ),
    (
        "NAME-006",
        0,
        "A file named `sys` fails.",
        "my_module",
        "sys",
    ),
    (
        "NAME-006",
        0,
        "A file named `collections` fails.",
        "my_module",
        "collections",
    ),
    (
        "NAME-006",
        0,
        (
            "A file named after a private module of the library "
            "fails."
        ),
        "my_module",
        "_thread",
    ),
    (
        "NAME-006",
        0,
        "A file named `__future__` fails.",
        "my_module",
        "__future__",
    ),
    (
        "NAME-006",
        0,
        "A name that only contains a module name is allowed.",
        "jsonish",
        "json",
    ),
    (
        "NAME-006",
        0,
        "A name that starts like a module name is allowed.",
        "random_walk",
        "random",
    ),
    (
        "NAME-006",
        0,
        "A name with the module name and more is allowed.",
        "string_utils",
        "string",
    ),
    (
        "NAME-006",
        0,
        "A module that Python 3.12 removed is not in the list.",
        "imp",
        "os",
    ),
    (
        "NAME-006",
        0,
        (
            "A second module that Python 3.12 removed is not in the "
            "list."
        ),
        "distutils",
        "os",
    ),
    (
        "NAME-006",
        0,
        (
            "A test file named after a module and a prefix is "
            "allowed."
        ),
        "test_json",
        "json",
    ),
    (
        "NAME-006",
        0,
        (
            "The comparison is exact, so a capital letter makes "
            "another name."
        ),
        "Json",
        "json",
    ),
]
