# python-kind: library
"""Clauses for LIB-001 and LIB-002.

Version 5 clauses for LIB-001 and LIB-002 (decision 021).

Each row: rule, 0 (the number is taken from the order), what that part
of the rule text requires, a sample that must pass the rule, and a
sample that must fail it. The clauses for the parts added to older rules
(CFG-008, STX-001, STX-002, REQ-002, NAM-005) are in their own tables.
"""

__all__ = ["CLAUSES"]

LIB_001 = "LIB-001"
IMPORT_FROM_THE_CURRENT_DIRECTORY = "import-from-the-current-directory"
DOT_COMMAND = "dot-command"
LIB_002 = "LIB-002"
DECLARED_AFTER_SCRIPT_NAME = "declared-after-script-name"
IMPORT_WITHOUT_DECLARATION = "import-without-declaration"
OTHER_FORM = "other-form"

CLAUSES = [
    # LIB-001: the permitted forms of import.
    (
        LIB_001, 0,
        "A library imported relative to the current directory (`./`, `../`) "
        "is accepted.",
        IMPORT_FROM_THE_CURRENT_DIRECTORY,
        DOT_COMMAND,
    ),
    (
        LIB_001, 0,
        "A library imported relative to the script, "
        "`\"${SCRIPT_DIR}dir/name.sh\"`, is accepted.",
        "import-from-the-script-directory",
        "slash-after-script-dir",
    ),
    (
        LIB_001, 0,
        "A library imported relative to an imported `_DIR` environment "
        "value, `\"${LIB_DIR}/dir/name.sh\"`, is accepted.",
        "import-from-an-environment-directory",
        "directory-variable-not-imported",
    ),
    (
        LIB_001, 0,
        "The `.` command is reported: the word is `source`.",
        IMPORT_FROM_THE_CURRENT_DIRECTORY,
        DOT_COMMAND,
    ),
    (
        LIB_001, 0,
        "A second argument, or a redirect, is reported.",
        IMPORT_FROM_THE_CURRENT_DIRECTORY,
        "extra-argument-and-redirect",
    ),
    (
        LIB_001, 0,
        "A path with an expansion other than the leading directory variable "
        "is reported.",
        IMPORT_FROM_THE_CURRENT_DIRECTORY,
        "path-with-another-expansion",
    ),
    (
        LIB_001, 0,
        "A file name that does not end in `.sh`, or has capitals, is "
        "reported.",
        IMPORT_FROM_THE_CURRENT_DIRECTORY,
        "not-a-script-name",
    ),
    (
        LIB_001, 0,
        "A folder part that is not `.`, `..` or lower-case letters, digits, "
        "`-` and `_` is reported.",
        IMPORT_FROM_THE_CURRENT_DIRECTORY,
        "folder-with-capitals-and-spaces",
    ),
    (
        LIB_001, 0,
        "A path relative to the current directory is single-quoted: it has "
        "no expansion (QUO-004), so double quotes are reported.",
        IMPORT_FROM_THE_CURRENT_DIRECTORY,
        "double-quoted-path-without-expansion",
    ),
    (
        LIB_001, 0,
        "An unquoted path is reported.",
        IMPORT_FROM_THE_CURRENT_DIRECTORY,
        "unquoted-path",
    ),
    (
        LIB_001, 0,
        "A bare name (searched in `PATH`) or an absolute path is reported: "
        "the path starts `./`, `../` or a directory variable.",
        IMPORT_FROM_THE_CURRENT_DIRECTORY,
        "bare-name-or-absolute-path",
    ),
    (
        LIB_001, 0,
        "A `/` after `${SCRIPT_DIR}` is reported: `SCRIPT_DIR` already ends "
        "in `/`.",
        "import-from-the-script-directory",
        "slash-after-script-dir",
    ),
    (
        LIB_001, 0,
        "A directory variable that is not an imported value whose name ends "
        "`_DIR` is reported.",
        "import-from-an-environment-directory",
        "directory-variable-not-imported",
    ),
    (
        LIB_001, 0,
        "An import inside a function or a block is reported: it is a "
        "top-level line.",
        IMPORT_FROM_THE_CURRENT_DIRECTORY,
        "import-in-a-function",
    ),
    (
        LIB_001, 0,
        "A script that imports nothing is not affected.",
        "no-import",
        DOT_COMMAND,
    ),
    (
        LIB_001, 0,
        "The configuration-file line is left to CFG-008.",
        "the-configuration-file-line-is-cfg-008s",
        DOT_COMMAND,
    ),
    (
        LIB_001, 0,
        "A library file is not checked by this rule.",
        "library-is-exempt",
        DOT_COMMAND,
    ),
    # LIB-002: the SCRIPT_DIR constant.
    (
        LIB_002, 0,
        "The declaration straight after SCRIPT_NAME is accepted.",
        DECLARED_AFTER_SCRIPT_NAME,
        IMPORT_WITHOUT_DECLARATION,
    ),
    (
        LIB_002, 0,
        "An import from `${SCRIPT_DIR}` without the declaration is reported.",
        DECLARED_AFTER_SCRIPT_NAME,
        IMPORT_WITHOUT_DECLARATION,
    ),
    (
        LIB_002, 0,
        "Imports that do not use `SCRIPT_DIR` need no declaration.",
        "imports-that-do-not-use-script-dir",
        IMPORT_WITHOUT_DECLARATION,
    ),
    (
        LIB_002, 0,
        "A declaration in any other form is reported.",
        DECLARED_AFTER_SCRIPT_NAME,
        OTHER_FORM,
    ),
    (
        LIB_002, 0,
        "A second declaration is reported.",
        DECLARED_AFTER_SCRIPT_NAME,
        "declared-twice",
    ),
    (
        LIB_002, 0,
        "A declaration before SCRIPT_NAME is reported.",
        DECLARED_AFTER_SCRIPT_NAME,
        "before-script-name",
    ),
    (
        LIB_002, 0,
        "A script that imports nothing and declares nothing is not affected.",
        "no-import-no-declaration",
        OTHER_FORM,
    ),
    (
        LIB_002, 0,
        "A correct declaration without an import is accepted here (UNU-001 "
        "reports it unread).",
        "declared-without-an-import",
        OTHER_FORM,
    ),
    (
        LIB_002, 0,
        "A library file is not checked by this rule.",
        "library-is-exempt",
        OTHER_FORM,
    ),
]
