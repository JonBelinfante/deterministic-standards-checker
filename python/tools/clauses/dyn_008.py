# python-kind: library
"""The clauses of DYN-008, one for each statement."""

__all__ = ["CLAUSES"]

DYN_008 = "DYN-008"
A_PROPERTY = "a_property"
GET = "get"

CLAUSES = [
    (
        DYN_008,
        0,
        "A property is allowed.",
        A_PROPERTY,
        GET,
    ),
    (
        DYN_008,
        0,
        "Other special methods are allowed.",
        "other_methods",
        GET,
    ),
    (
        DYN_008,
        0,
        "A function outside a class is allowed.",
        "a_function_outside_a_class",
        GET,
    ),
    (
        DYN_008,
        0,
        "A function in a method is allowed.",
        "a_function_in_a_method",
        GET,
    ),
    (
        DYN_008,
        0,
        "`__get__` fails.",
        A_PROPERTY,
        GET,
    ),
    (
        DYN_008,
        0,
        "`__set__` fails.",
        A_PROPERTY,
        "set",
    ),
    (
        DYN_008,
        0,
        "`__delete__` fails.",
        A_PROPERTY,
        "delete",
    ),
    (
        DYN_008,
        0,
        "`__set_name__` fails.",
        A_PROPERTY,
        "set_name",
    ),
    (
        DYN_008,
        0,
        "An async `__get__` fails.",
        A_PROPERTY,
        "async_get",
    ),
]
