# python-kind: library
"""The clauses of SCOPE-003, one for each statement."""

__all__ = ["CLAUSES"]

SCOPE_003 = "SCOPE-003"
A_DEFINED_NAME = "a_defined_name"
AN_UNDEFINED_NAME = "an_undefined_name"

CLAUSES = [
    (
        SCOPE_003,
        0,
        "A defined name is allowed.",
        A_DEFINED_NAME,
        AN_UNDEFINED_NAME,
    ),
    (
        SCOPE_003,
        0,
        "A builtin is allowed.",
        "a_builtin",
        AN_UNDEFINED_NAME,
    ),
    (
        SCOPE_003,
        0,
        "An imported name is allowed.",
        "an_imported_name",
        AN_UNDEFINED_NAME,
    ),
    (
        SCOPE_003,
        0,
        "A name defined later and used in a function is allowed.",
        "a_name_defined_later_and_used_in_a_function",
        AN_UNDEFINED_NAME,
    ),
    (
        SCOPE_003,
        0,
        "The names of a module are allowed.",
        "module_names",
        AN_UNDEFINED_NAME,
    ),
    (
        SCOPE_003,
        0,
        "A wildcard import silences the rule.",
        "a_wildcard_import",
        AN_UNDEFINED_NAME,
    ),
    (
        SCOPE_003,
        0,
        "A parameter is allowed.",
        "a_parameter",
        AN_UNDEFINED_NAME,
    ),
    (
        SCOPE_003,
        0,
        "A name of a comprehension is allowed.",
        "a_comprehension_name",
        "in_a_comprehension",
    ),
    (
        SCOPE_003,
        0,
        "An undefined name fails.",
        A_DEFINED_NAME,
        AN_UNDEFINED_NAME,
    ),
    (
        SCOPE_003,
        0,
        "An undefined name at module level fails.",
        A_DEFINED_NAME,
        "an_undefined_name_at_module_level",
    ),
    (
        SCOPE_003,
        0,
        "An undefined call fails.",
        A_DEFINED_NAME,
        "an_undefined_call",
    ),
    (
        SCOPE_003,
        0,
        "A misspelt name fails.",
        A_DEFINED_NAME,
        "a_misspelt_name",
    ),
    (
        SCOPE_003,
        0,
        "An undefined name in a comprehension fails.",
        A_DEFINED_NAME,
        "in_a_comprehension",
    ),
]
