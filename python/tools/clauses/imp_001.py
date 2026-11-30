# python-kind: library
"""The clauses of IMP-001, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "IMP-001",
        0,
        "An import of named names is allowed.",
        "named_imports",
        "a_wildcard",
    ),
    (
        "IMP-001",
        0,
        "A wildcard import fails.",
        "named_imports",
        "a_wildcard",
    ),
    (
        "IMP-001",
        0,
        "A wildcard import from a package fails.",
        "named_imports",
        "a_wildcard_from_a_package",
    ),
    (
        "IMP-001",
        0,
        "A relative wildcard import fails.",
        "named_imports",
        "a_relative_wildcard",
    ),
]
