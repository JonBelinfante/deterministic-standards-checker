# python-kind: library
"""The clauses of DYN-003, one for each statement."""

__all__ = ["CLAUSES"]

DYN_003 = "DYN-003"
A_LITERAL_NAME = "a_literal_name"
A_NAME = "a_name"

CLAUSES = [
    (
        DYN_003,
        0,
        "A literal name is allowed.",
        A_LITERAL_NAME,
        A_NAME,
    ),
    (
        DYN_003,
        0,
        "A literal name with a default is allowed.",
        "a_literal_name_and_default",
        A_NAME,
    ),
    (
        DYN_003,
        0,
        "`hasattr` with a literal is allowed.",
        "hasattr_with_a_literal",
        "hasattr_with_an_f_string",
    ),
    (
        DYN_003,
        0,
        "`setattr` with a literal is allowed.",
        "setattr_with_a_literal",
        "setattr_with_a_name",
    ),
    (
        DYN_003,
        0,
        "`delattr` with a literal is allowed.",
        "delattr_with_a_literal",
        "delattr_with_a_sum",
    ),
    (
        DYN_003,
        0,
        "A method called `getattr` is allowed.",
        "a_method_called_getattr",
        A_NAME,
    ),
    (
        DYN_003,
        0,
        "A call with one argument is allowed.",
        "one_argument",
        A_NAME,
    ),
    (
        DYN_003,
        0,
        "`getattr` with a name fails.",
        A_LITERAL_NAME,
        A_NAME,
    ),
    (
        DYN_003,
        0,
        "`setattr` with a name fails.",
        A_LITERAL_NAME,
        "setattr_with_a_name",
    ),
    (
        DYN_003,
        0,
        "`hasattr` with an f-string fails.",
        A_LITERAL_NAME,
        "hasattr_with_an_f_string",
    ),
    (
        DYN_003,
        0,
        "`delattr` with a sum fails.",
        A_LITERAL_NAME,
        "delattr_with_a_sum",
    ),
    (
        DYN_003,
        0,
        "Bytes are not a literal name.",
        A_LITERAL_NAME,
        "bytes_as_the_name",
    ),
]
