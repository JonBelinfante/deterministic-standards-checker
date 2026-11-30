# python-kind: library
"""The clauses of DYN-005, one for each statement."""

__all__ = ["CLAUSES"]

DYN_005 = "DYN-005"
A_DICT = "a_dict"
GLOBALS = "globals"
VARS_OF_A_NAME = "vars_of_a_name"

CLAUSES = [
    (
        DYN_005,
        0,
        "A dict is allowed.",
        A_DICT,
        GLOBALS,
    ),
    (
        DYN_005,
        0,
        "A method called `vars` is allowed.",
        "a_method_called_vars",
        VARS_OF_A_NAME,
    ),
    (
        DYN_005,
        0,
        "The name `vars` with no call is allowed.",
        "a_name_alone",
        VARS_OF_A_NAME,
    ),
    (
        DYN_005,
        0,
        "A call of another name is allowed.",
        "another_name",
        GLOBALS,
    ),
    (
        DYN_005,
        0,
        "`globals()` fails.",
        A_DICT,
        GLOBALS,
    ),
    (
        DYN_005,
        0,
        "`locals()` fails.",
        A_DICT,
        "locals",
    ),
    (
        DYN_005,
        0,
        "`vars(x)` fails.",
        A_DICT,
        VARS_OF_A_NAME,
    ),
    (
        DYN_005,
        0,
        "`vars()` fails.",
        A_DICT,
        "vars_with_no_argument",
    ),
]
