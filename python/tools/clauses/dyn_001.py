# python-kind: library
"""The clauses of DYN-001, one for each statement."""

__all__ = ["CLAUSES"]

DYN_001 = "DYN-001"
ANOTHER_CALL = "another_call"
EVAL = "eval"
COMPILE = "compile"

CLAUSES = [
    (
        DYN_001,
        0,
        "Another call is allowed.",
        ANOTHER_CALL,
        EVAL,
    ),
    (
        DYN_001,
        0,
        "`re.compile` is allowed.",
        "re_compile",
        COMPILE,
    ),
    (
        DYN_001,
        0,
        "A `compile` imported from `re` is allowed.",
        "an_imported_compile",
        COMPILE,
    ),
    (
        DYN_001,
        0,
        "A method called `eval` is allowed.",
        "a_method_called_eval",
        EVAL,
    ),
    (
        DYN_001,
        0,
        "The name `eval` with no call is allowed.",
        "a_name_alone",
        EVAL,
    ),
    (
        DYN_001,
        0,
        "`eval` fails.",
        ANOTHER_CALL,
        EVAL,
    ),
    (
        DYN_001,
        0,
        "`exec` fails.",
        ANOTHER_CALL,
        "exec",
    ),
    (
        DYN_001,
        0,
        "`compile` fails.",
        ANOTHER_CALL,
        COMPILE,
    ),
    (
        DYN_001,
        0,
        "A call at module level fails.",
        ANOTHER_CALL,
        "at_module_level",
    ),
]
