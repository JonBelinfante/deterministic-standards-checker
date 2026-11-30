# python-kind: library
"""The clauses of FLOW-009, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "FLOW-009",
        0,
        "A file with no `global` is allowed.",
        "no_globals",
        "global",
    ),
    (
        "FLOW-009",
        0,
        "A `global` statement fails.",
        "no_globals",
        "global",
    ),
    (
        "FLOW-009",
        0,
        "A `nonlocal` statement fails.",
        "no_globals",
        "nonlocal",
    ),
    (
        "FLOW-009",
        0,
        "A `global` at module level fails.",
        "no_globals",
        "global_at_module_level",
    ),
]
