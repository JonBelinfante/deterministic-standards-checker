# python-kind: library
"""The clauses of IMP-005, one for each statement."""

__all__ = ["CLAUSES"]

IMP_005 = "IMP-005"
ONE_MODULE_EACH = "one_module_each"
TWO_MODULES = "two_modules"

CLAUSES = [
    (
        IMP_005,
        0,
        "One module for each `import` is allowed.",
        ONE_MODULE_EACH,
        TWO_MODULES,
    ),
    (
        IMP_005,
        0,
        "An `import` of two modules fails.",
        ONE_MODULE_EACH,
        TWO_MODULES,
    ),
    (
        IMP_005,
        0,
        "An `import` of three modules fails.",
        ONE_MODULE_EACH,
        "three_modules",
    ),
    (
        IMP_005,
        0,
        "An `import` of two aliased modules fails.",
        ONE_MODULE_EACH,
        "two_modules_with_aliases",
    ),
    (
        IMP_005,
        0,
        "A `from` import of two names is allowed.",
        ONE_MODULE_EACH,
        TWO_MODULES,
    ),
]
