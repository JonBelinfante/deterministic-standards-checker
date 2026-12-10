# python-kind: library
"""Clauses for the interactive scripts of version 9 (decision 030).

Version 9 clauses for LIB-006, LIB-007 and INT-001 to INT-005. The
clauses that the new header line adds to HDR-004 and TIR-002 are in
their version 2 tables. Row: rule, 0, what that part of the rule text
requires, a passing sample, a failing sample.
"""

__all__ = ["CLAUSES"]

INTERACTIVE = "interactive"
READ_P = "read-p"
NO_YES_OPTION = "no-yes-option"
LIB_006 = "LIB-006"
LIB_007 = "LIB-007"
AFTER_RUNTIME = "after-runtime"
INT_001 = "INT-001"
DECLARED_AND_USED = "declared-and-used"
INT_002 = "INT-002"
ASK_AND_CONFIRM = "ask-and-confirm"
INT_003 = "INT-003"
CONFIRM_WITH_YES = "confirm-with-yes"
INT_004 = "INT-004"
PAINT_ONLY = "paint-only"
INT_005 = "INT-005"
NO_PROMPT = "no-prompt"

CLAUSES = [
    # LIB-006: `interactive.sh` is the standard's text, word for word.
    (
        LIB_006, 0,
        "`interactive.sh` equal to the standard's text is accepted.",
        INTERACTIVE,
        INTERACTIVE,
    ),
    (
        LIB_006, 0,
        "A line of code that differs from the standard's text is reported.",
        INTERACTIVE,
        INTERACTIVE,
    ),
    # LIB-007: the import of `interactive.sh`.
    (
        LIB_007, 0,
        "`source \"${SCRIPT_DIR}interactive.sh\"` straight after the "
        "import of `runtime.sh` is accepted.",
        AFTER_RUNTIME,
        "not-straight-after-runtime",
    ),
    (
        LIB_007, 0,
        "A script that does not import `interactive.sh` is not affected.",
        "no-interactive-import",
        "current-directory-form",
    ),
    (
        LIB_007, 0,
        "The current-directory form, `source './interactive.sh'`, is "
        "reported.",
        AFTER_RUNTIME,
        "current-directory-form",
    ),
    (
        LIB_007, 0,
        "A folder in the path, `${SCRIPT_DIR}lib/interactive.sh`, is "
        "reported.",
        AFTER_RUNTIME,
        "folder-in-the-path",
    ),
    (
        LIB_007, 0,
        "An import of `interactive.sh` without `runtime.sh` before it is "
        "reported, because its functions call `die`.",
        AFTER_RUNTIME,
        "without-runtime",
    ),
    (
        LIB_007, 0,
        "`interactive.sh` imported after another library is reported.",
        AFTER_RUNTIME,
        "not-straight-after-runtime",
    ),
    (
        LIB_007, 0,
        "`interactive.sh` imported twice is reported at the second.",
        AFTER_RUNTIME,
        "imported-twice",
    ),
    (
        LIB_007, 0,
        "A script that imports `interactive.sh` and defines one of its "
        "functions again is reported at the definition.",
        AFTER_RUNTIME,
        "defines-a-library-function",
    ),
    (
        LIB_007, 0,
        "`TERM` declared again in a script that imports `interactive.sh` "
        "is reported: the library makes it read-only.",
        AFTER_RUNTIME,
        "declares-term",
    ),
    # INT-001: the header line and its use.
    (
        INT_001, 0,
        "`# Interactive: yes` in a script that imports the library and "
        "calls one of its functions is accepted.",
        DECLARED_AND_USED,
        "no-import",
    ),
    (
        INT_001, 0,
        "A script with no `# Interactive:` line is not affected.",
        "no-line",
        "not-yes",
    ),
    (
        INT_001, 0,
        "A value other than `yes` is reported at the line.",
        DECLARED_AND_USED,
        "not-yes",
    ),
    (
        INT_001, 0,
        "The line in a library is reported: only an executable is "
        "interactive.",
        DECLARED_AND_USED,
        "in-a-library",
    ),
    (
        INT_001, 0,
        "A script that declares it and does not import `interactive.sh` is "
        "reported.",
        DECLARED_AND_USED,
        "no-import",
    ),
    (
        INT_001, 0,
        "A script that declares it and imports the library, but calls none "
        "of `ask`, `confirm` and `paint`, is reported.",
        DECLARED_AND_USED,
        "no-use",
    ),
    # INT-002: ask only through the library.
    (
        INT_002, 0,
        "`ask` and `confirm` are the way to ask.",
        ASK_AND_CONFIRM,
        READ_P,
    ),
    (
        INT_002, 0,
        "A `read` of a file or a here-string for data is not a prompt.",
        "a-data-read-is-not-a-prompt",
        READ_P,
    ),
    (
        INT_002, 0,
        "`read -p` is reported.",
        ASK_AND_CONFIRM,
        READ_P,
    ),
    (
        INT_002, 0,
        "`select` is reported.",
        ASK_AND_CONFIRM,
        "select-menu",
    ),
    (
        INT_002, 0,
        "The word `/dev/tty` is reported.",
        ASK_AND_CONFIRM,
        "terminal",
    ),
    # INT-003: confirm and --yes.
    (
        INT_003, 0,
        "`confirm \"${assume_yes}\" 'Question?'` with a `--yes` branch is "
        "accepted.",
        CONFIRM_WITH_YES,
        NO_YES_OPTION,
    ),
    (
        INT_003, 0,
        "A script that does not call `confirm` needs no `--yes`.",
        "no-confirm",
        NO_YES_OPTION,
    ),
    (
        INT_003, 0,
        "A script that calls `confirm` and has no `--yes` branch is "
        "reported.",
        CONFIRM_WITH_YES,
        NO_YES_OPTION,
    ),
    (
        INT_003, 0,
        "A first argument that is a fixed word is reported.",
        CONFIRM_WITH_YES,
        "fixed-first-argument",
    ),
    (
        INT_003, 0,
        "A call with one argument is reported.",
        CONFIRM_WITH_YES,
        "one-argument",
    ),
    # INT-004: colour only through `paint`.
    (
        INT_004, 0,
        "`paint` is the way to write colour.",
        PAINT_ONLY,
        "escape-sequence",
    ),
    (
        INT_004, 0,
        "An escape sequence in the text of a word is reported.",
        PAINT_ONLY,
        "escape-sequence",
    ),
    (
        INT_004, 0,
        "An escape sequence in `$'...'` is reported.",
        PAINT_ONLY,
        "ansi-c-quote",
    ),
    (
        INT_004, 0,
        "`tput` with a colour or a style is reported.",
        PAINT_ONLY,
        "tput-colour",
    ),
    (
        INT_004, 0,
        "`tput` for something else, such as `cols`, is not colour.",
        "tput-cols-is-not-colour",
        "tput-colour",
    ),
    # INT-005: no prompt without the header line.
    (
        INT_005, 0,
        "A script with no prompt and no `# Interactive:` line is accepted.",
        NO_PROMPT,
        READ_P,
    ),
    (
        INT_005, 0,
        "A script that declares it is judged by INT-001 and INT-002, not "
        "by this rule.",
        "declared",
        READ_P,
    ),
    (
        INT_005, 0,
        "`read -p` without the line is reported.",
        NO_PROMPT,
        READ_P,
    ),
    (
        INT_005, 0,
        "`select` without the line is reported.",
        NO_PROMPT,
        "select-menu",
    ),
    (
        INT_005, 0,
        "The word `/dev/tty` without the line is reported.",
        NO_PROMPT,
        "terminal",
    ),
    (
        INT_005, 0,
        "An import of `interactive.sh` without the line is reported.",
        NO_PROMPT,
        "import",
    ),
]
