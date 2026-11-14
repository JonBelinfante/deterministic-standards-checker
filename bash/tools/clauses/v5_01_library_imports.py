"""Version 5 clauses for LIB-001 and LIB-002 (decision 021).

Each row: rule, 0 (the number is taken from the order), what that part of the rule text requires, a sample that
must pass the rule, and a sample that must fail it. The clauses for the parts added to older rules (CFG-008, STX-001,
STX-002, REQ-002, NAM-005) are in their own tables.
"""
CLAUSES = [
    # LIB-001: the permitted forms of import.
    ("LIB-001", 0, 'A library imported relative to the current directory (`./`, `../`) is accepted.', "import-from-the-current-directory", "dot-command"),
    ("LIB-001", 0, 'A library imported relative to the script, `"${SCRIPT_DIR}dir/name.sh"`, is accepted.', "import-from-the-script-directory", "slash-after-script-dir"),
    ("LIB-001", 0, 'A library imported relative to an imported `_DIR` environment value, `"${LIB_DIR}/dir/name.sh"`, is accepted.', "import-from-an-environment-directory", "directory-variable-not-imported"),
    ("LIB-001", 0, 'The `.` command is reported: the word is `source`.', "import-from-the-current-directory", "dot-command"),
    ("LIB-001", 0, 'A second argument, or a redirect, is reported.', "import-from-the-current-directory", "extra-argument-and-redirect"),
    ("LIB-001", 0, 'A path with an expansion other than the leading directory variable is reported.', "import-from-the-current-directory", "path-with-another-expansion"),
    ("LIB-001", 0, 'A file name that does not end in `.sh`, or has capitals, is reported.', "import-from-the-current-directory", "not-a-script-name"),
    ("LIB-001", 0, 'A folder part that is not `.`, `..` or lower-case letters, digits, `-` and `_` is reported.', "import-from-the-current-directory", "folder-with-capitals-and-spaces"),
    ("LIB-001", 0, "A path relative to the current directory is single-quoted: it has no expansion (QUO-004), so double quotes are reported.", "import-from-the-current-directory", "double-quoted-path-without-expansion"),
    ("LIB-001", 0, 'An unquoted path is reported.', "import-from-the-current-directory", "unquoted-path"),
    ("LIB-001", 0, 'A bare name (searched in `PATH`) or an absolute path is reported: the path starts `./`, `../` or a directory variable.', "import-from-the-current-directory", "bare-name-or-absolute-path"),
    ("LIB-001", 0, 'A `/` after `${SCRIPT_DIR}` is reported: `SCRIPT_DIR` already ends in `/`.', "import-from-the-script-directory", "slash-after-script-dir"),
    ("LIB-001", 0, 'A directory variable that is not an imported value whose name ends `_DIR` is reported.', "import-from-an-environment-directory", "directory-variable-not-imported"),
    ("LIB-001", 0, 'An import inside a function or a block is reported: it is a top-level line.', "import-from-the-current-directory", "import-in-a-function"),
    ("LIB-001", 0, 'A script that imports nothing is not affected.', "no-import", "dot-command"),
    ("LIB-001", 0, 'The configuration-file line is left to CFG-008.', "the-configuration-file-line-is-cfg-008s", "dot-command"),
    ("LIB-001", 0, 'A library file is not checked by this rule.', "library-is-exempt", "dot-command"),
    # LIB-002: the SCRIPT_DIR constant.
    ("LIB-002", 0, 'The declaration straight after SCRIPT_NAME is accepted.', "declared-after-script-name", "import-without-declaration"),
    ("LIB-002", 0, 'An import from `${SCRIPT_DIR}` without the declaration is reported.', "declared-after-script-name", "import-without-declaration"),
    ("LIB-002", 0, 'Imports that do not use `SCRIPT_DIR` need no declaration.', "imports-that-do-not-use-script-dir", "import-without-declaration"),
    ("LIB-002", 0, 'A declaration in any other form is reported.', "declared-after-script-name", "other-form"),
    ("LIB-002", 0, 'A second declaration is reported.', "declared-after-script-name", "declared-twice"),
    ("LIB-002", 0, 'A declaration before SCRIPT_NAME is reported.', "declared-after-script-name", "before-script-name"),
    ("LIB-002", 0, 'A script that imports nothing and declares nothing is not affected.', "no-import-no-declaration", "other-form"),
    ("LIB-002", 0, 'A correct declaration without an import is accepted here (UNU-001 reports it unread).', "declared-without-an-import", "other-form"),
    ("LIB-002", 0, 'A library file is not checked by this rule.', "library-is-exempt", "other-form"),
]
