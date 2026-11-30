# python-kind: library
"""The clauses of IMP-002, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "IMP-002",
        0,
        "An absolute import is allowed.",
        "absolute_imports",
        "one_dot",
    ),
    (
        "IMP-002",
        0,
        "An import with one dot fails.",
        "absolute_imports",
        "one_dot",
    ),
    (
        "IMP-002",
        0,
        "An import with two dots fails.",
        "absolute_imports",
        "two_dots",
    ),
    (
        "IMP-002",
        0,
        "An import of a module after the dot fails.",
        "absolute_imports",
        "a_module_after_the_dot",
    ),
    (
        "IMP-002",
        0,
        "A relative import in a function fails.",
        "absolute_imports",
        "a_relative_import_in_a_function",
    ),
]
