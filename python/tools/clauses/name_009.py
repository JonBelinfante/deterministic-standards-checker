# python-kind: library
"""The clauses of NAME-009, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "NAME-009",
        0,
        "A file name is lower case with underscores.",
        "lower_with_under",
        "MyModule",
    ),
    (
        "NAME-009",
        0,
        "A file name has no dash.",
        "lower_with_under",
        "my-script",
    ),
    (
        "NAME-009",
        0,
        "A file name is not in camel case.",
        "lower_with_under",
        "camelCase",
    ),
    (
        "NAME-009",
        0,
        "A file name is not in capitals.",
        "lower_with_under",
        "UPPER",
    ),
    (
        "NAME-009",
        0,
        "A file name does not start with a digit.",
        "a1_b2",
        "1abc",
    ),
    (
        "NAME-009",
        0,
        "A file name has no dot but the one of the extension.",
        "lower_with_under",
        "a.b",
    ),
    (
        "NAME-009",
        0,
        "A file name has no space.",
        "lower_with_under",
        "with space",
    ),
    (
        "NAME-009",
        0,
        "A dash and an underscore together fail.",
        "lower_with_under",
        "dash-and_under",
    ),
    (
        "NAME-009",
        0,
        "A file name has only ASCII letters.",
        "lower_with_under",
        "café",
    ),
    (
        "NAME-009",
        0,
        "Digits are allowed after the first character.",
        "a1_b2",
        "1abc",
    ),
    (
        "NAME-009",
        0,
        "A leading underscore is allowed.",
        "_private",
        "MyModule",
    ),
    (
        "NAME-009",
        0,
        "The names of `__init__` and `__main__` are allowed.",
        "__init__",
        "my-script",
    ),
    (
        "NAME-009",
        0,
        "A name that ends in an underscore is allowed.",
        "trailing_",
        "my-script",
    ),
    (
        "NAME-009",
        0,
        "A name of one letter is allowed here.",
        "x",
        "my-script",
    ),
    (
        "NAME-009",
        0,
        "`__main__` is allowed.",
        "__main__",
        "UPPER",
    ),
]
