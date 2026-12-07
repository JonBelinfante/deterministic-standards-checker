# python-kind: library
"""The clauses of IMP-001, one for each statement."""

__all__ = ["CLAUSES"]

IMP_001 = "IMP-001"
NAMED_IMPORTS = "named_imports"

CLAUSES = [
    (
        IMP_001,
        0,
        "An import of named names is allowed.",
        NAMED_IMPORTS,
        "a_wildcard",
    ),
    (
        IMP_001,
        0,
        "A wildcard import fails.",
        NAMED_IMPORTS,
        "a_wildcard",
    ),
    (
        IMP_001,
        0,
        "A wildcard import from a package fails.",
        NAMED_IMPORTS,
        "a_wildcard_from_a_package",
    ),
    (
        IMP_001,
        0,
        "A relative wildcard import fails.",
        NAMED_IMPORTS,
        "a_relative_wildcard",
    ),
]
