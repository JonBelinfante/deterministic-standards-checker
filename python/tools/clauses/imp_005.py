# python-kind: library
"""The clauses of IMP-005, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "IMP-005",
        0,
        "One module for each `import` is allowed.",
        "one_module_each",
        "two_modules",
    ),
    (
        "IMP-005",
        0,
        "An `import` of two modules fails.",
        "one_module_each",
        "two_modules",
    ),
    (
        "IMP-005",
        0,
        "An `import` of three modules fails.",
        "one_module_each",
        "three_modules",
    ),
    (
        "IMP-005",
        0,
        "An `import` of two aliased modules fails.",
        "one_module_each",
        "two_modules_with_aliases",
    ),
    (
        "IMP-005",
        0,
        "A `from` import of two names is allowed.",
        "one_module_each",
        "two_modules",
    ),
]
