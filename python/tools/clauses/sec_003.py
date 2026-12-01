# python-kind: library
"""The clauses of SEC-003, one for each statement."""

__all__ = ["CLAUSES"]

SEC_003 = "SEC-003"
MKSTEMP = "mkstemp"
MKTEMP = "mktemp"

CLAUSES = [
    (
        SEC_003,
        0,
        "`mkstemp` is allowed.",
        MKSTEMP,
        MKTEMP,
    ),
    (
        SEC_003,
        0,
        "`NamedTemporaryFile` is allowed.",
        "a_named_file",
        MKTEMP,
    ),
    (
        SEC_003,
        0,
        "An `mktemp` of another name is allowed.",
        "another_mktemp",
        MKTEMP,
    ),
    (
        SEC_003,
        0,
        "`tempfile.mktemp` fails.",
        MKSTEMP,
        MKTEMP,
    ),
    (
        SEC_003,
        0,
        "An imported `mktemp` fails.",
        MKSTEMP,
        "an_imported_mktemp",
    ),
]
