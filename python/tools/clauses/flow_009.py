# python-kind: library
"""The clauses of FLOW-009, one for each statement."""

__all__ = ["CLAUSES"]

FLOW_009 = "FLOW-009"
NO_GLOBALS = "no_globals"

CLAUSES = [
    (
        FLOW_009,
        0,
        "A file with no `global` is allowed.",
        NO_GLOBALS,
        "global",
    ),
    (
        FLOW_009,
        0,
        "A `global` statement fails.",
        NO_GLOBALS,
        "global",
    ),
    (
        FLOW_009,
        0,
        "A `nonlocal` statement fails.",
        NO_GLOBALS,
        "nonlocal",
    ),
    (
        FLOW_009,
        0,
        "A `global` at module level fails.",
        NO_GLOBALS,
        "global_at_module_level",
    ),
]
