# python-kind: library
"""The clauses of SCOPE-001, one for each statement."""

__all__ = ["CLAUSES"]

SCOPE_001 = "SCOPE-001"
A_USED_IMPORT = "a_used_import"
AN_UNUSED_IMPORT = "an_unused_import"

CLAUSES = [
    (
        SCOPE_001,
        0,
        "An import that is used is allowed.",
        A_USED_IMPORT,
        AN_UNUSED_IMPORT,
    ),
    (
        SCOPE_001,
        0,
        "An import used in a function is allowed.",
        "used_in_a_function",
        AN_UNUSED_IMPORT,
    ),
    (
        SCOPE_001,
        0,
        "An import listed in `__all__` is allowed.",
        "listed_in_all",
        AN_UNUSED_IMPORT,
    ),
    (
        SCOPE_001,
        0,
        "A `__future__` import is allowed.",
        "a_future_import",
        AN_UNUSED_IMPORT,
    ),
    (
        SCOPE_001,
        0,
        "An import used in an annotation is allowed.",
        "used_in_an_annotation",
        AN_UNUSED_IMPORT,
    ),
    (
        SCOPE_001,
        0,
        "A submodule import that is used is allowed.",
        "a_submodule_used",
        "an_unused_submodule",
    ),
    (
        SCOPE_001,
        0,
        "An alias that is used is allowed.",
        "used_by_an_alias",
        "an_unused_alias",
    ),
    (
        SCOPE_001,
        0,
        "An unused import fails.",
        A_USED_IMPORT,
        AN_UNUSED_IMPORT,
    ),
    (
        SCOPE_001,
        0,
        "An unused `from` import fails.",
        A_USED_IMPORT,
        "an_unused_from_import",
    ),
    (
        SCOPE_001,
        0,
        "An unused alias fails.",
        A_USED_IMPORT,
        "an_unused_alias",
    ),
    (
        SCOPE_001,
        0,
        "An unused import in a function fails.",
        A_USED_IMPORT,
        "an_unused_import_in_a_function",
    ),
    (
        SCOPE_001,
        0,
        "An unused submodule import fails.",
        A_USED_IMPORT,
        "an_unused_submodule",
    ),
    (
        SCOPE_001,
        0,
        "One unused name of two fails.",
        A_USED_IMPORT,
        "one_of_two_used",
    ),
]
