# python-kind: library
"""The clauses of SEC-008, one for each statement."""

__all__ = ["CLAUSES"]

SEC_008 = "SEC-008"
ANOTHER_IMPORT = "another_import"
IMPORT_PDB = "import_pdb"
A_BREAKPOINT = "a_breakpoint"

CLAUSES = [
    (
        SEC_008,
        0,
        "Another import is allowed.",
        ANOTHER_IMPORT,
        IMPORT_PDB,
    ),
    (
        SEC_008,
        0,
        "A function with a similar name is allowed.",
        "a_function_with_a_similar_name",
        A_BREAKPOINT,
    ),
    (
        SEC_008,
        0,
        "A method called `breakpoint` is allowed.",
        "a_method_called_breakpoint",
        A_BREAKPOINT,
    ),
    (
        SEC_008,
        0,
        "A module with `pdb` in its name is allowed.",
        "a_module_with_pdb_in_its_name",
        IMPORT_PDB,
    ),
    (
        SEC_008,
        0,
        "`breakpoint()` fails.",
        ANOTHER_IMPORT,
        A_BREAKPOINT,
    ),
    (
        SEC_008,
        0,
        "`import pdb` fails.",
        ANOTHER_IMPORT,
        IMPORT_PDB,
    ),
    (
        SEC_008,
        0,
        "`import ipdb` fails.",
        ANOTHER_IMPORT,
        "import_ipdb",
    ),
    (
        SEC_008,
        0,
        "`from pdb import` fails.",
        ANOTHER_IMPORT,
        "from_pdb",
    ),
    (
        SEC_008,
        0,
        "A submodule of `pdb` fails.",
        ANOTHER_IMPORT,
        "import_a_submodule",
    ),
    (
        SEC_008,
        0,
        "An import of `pdb` among others fails.",
        ANOTHER_IMPORT,
        "import_with_others",
    ),
]
