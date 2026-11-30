# python-kind: library
"""The clauses of IMP-002, one for each statement."""

__all__ = ["CLAUSES"]

IMP_002 = "IMP-002"
ABSOLUTE_IMPORTS = "absolute_imports"

CLAUSES = [
    (
        IMP_002,
        0,
        "An absolute import is allowed.",
        ABSOLUTE_IMPORTS,
        "one_dot",
    ),
    (
        IMP_002,
        0,
        "An import with one dot fails.",
        ABSOLUTE_IMPORTS,
        "one_dot",
    ),
    (
        IMP_002,
        0,
        "An import with two dots fails.",
        ABSOLUTE_IMPORTS,
        "two_dots",
    ),
    (
        IMP_002,
        0,
        "An import of a module after the dot fails.",
        ABSOLUTE_IMPORTS,
        "a_module_after_the_dot",
    ),
    (
        IMP_002,
        0,
        "A relative import in a function fails.",
        ABSOLUTE_IMPORTS,
        "a_relative_import_in_a_function",
    ),
]
