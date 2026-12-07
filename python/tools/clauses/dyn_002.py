# python-kind: library
"""The clauses of DYN-002, one for each statement."""

__all__ = ["CLAUSES"]

DYN_002 = "DYN-002"
A_PLAIN_IMPORT = "a_plain_import"
IMPORT_MODULE = "import_module"

CLAUSES = [
    (
        DYN_002,
        0,
        "A plain import of `importlib` is allowed.",
        A_PLAIN_IMPORT,
        IMPORT_MODULE,
    ),
    (
        DYN_002,
        0,
        "`find_spec` is allowed.",
        "find_spec",
        IMPORT_MODULE,
    ),
    (
        DYN_002,
        0,
        "A method called `import_module` is allowed.",
        "another_call",
        IMPORT_MODULE,
    ),
    (
        DYN_002,
        0,
        "`__import__` fails.",
        A_PLAIN_IMPORT,
        "dunder_import",
    ),
    (
        DYN_002,
        0,
        "`importlib.import_module` fails.",
        A_PLAIN_IMPORT,
        IMPORT_MODULE,
    ),
    (
        DYN_002,
        0,
        "An imported `import_module` fails.",
        A_PLAIN_IMPORT,
        "an_imported_function",
    ),
    (
        DYN_002,
        0,
        "An alias of `importlib` fails.",
        A_PLAIN_IMPORT,
        "an_alias",
    ),
]
