# python-kind: library
"""Clauses for PIP, FLO, ARR, FUN, HDC, HDR, REQ and CLI, part 3."""

__all__ = ["CLAUSES"]

ARR_005 = "ARR-005"
ARRAY_COMMAND = "array-command"
STRING_COMMAND = "string-command"
ARR_006 = "ARR-006"
PREFIX_TO_READ = "prefix-to-read"
ASSIGNED_ALONE = "assigned-alone"
FUN_001 = "FUN-001"
LOCAL_ASSIGNMENTS = "local-assignments"
DIRECT_USE = "direct-use"
FUN_002 = "FUN-002"
FOUR = "four"
FUN_003 = "FUN-003"
ORDINARY_NAMES = "ordinary-names"
HDC_001 = "HDC-001"
UNQUOTED_WITHOUT_EXPANSION = "unquoted-without-expansion"
HDC_002 = "HDC-002"
PLAIN = "plain"
STRIP_TABS = "strip-tabs"
HDC_003 = "HDC-003"
NAMES_THE_CONTENT = "names-the-content"
EOF = "eof"
HDC_004 = "HDC-004"
TWENTY_ONE_LINES = "twenty-one-lines"
HDC_005 = "HDC-005"
DATA = "data"

CLAUSES = [
    (
        ARR_005, 0,
        "A variable in command position behind a wrapper is reported.",
        ARRAY_COMMAND,
        "behind-a-wrapper",
    ),
    (
        ARR_005, 0,
        "A variable in command position after an assignment prefix is "
        "reported.",
        ARRAY_COMMAND,
        "prefix-assignment-then-variable",
    ),
    (
        ARR_005, 0,
        "A variable as an argument, not the command, is accepted.",
        "variable-that-is-not-a-command",
        STRING_COMMAND,
    ),
    (
        ARR_005, 0,
        "A command substitution in command position is not a parameter "
        "expansion.",
        "command-substitution-in-command-position-is-not-a-parameter",
        STRING_COMMAND,
    ),
    (
        ARR_005, 0,
        "A statement that is only an assignment has no command position.",
        "assignment-only",
        STRING_COMMAND,
    ),
    (
        ARR_005, 0,
        "`\"${cmd[0]}\"` in command position is reported: only the whole "
        "array runs.",
        ARRAY_COMMAND,
        "element-zero-is-not-the-command",
    ),
    (
        ARR_005, 0,
        "`command -v \"${tool}\"` is a lookup, not a command.",
        "command-v-is-a-lookup",
        STRING_COMMAND,
    ),
    # ARR-006: IFS is assigned only as a prefix to a single `read`.
    (
        ARR_006, 0,
        "`IFS=, read -r -a parts` is accepted.",
        PREFIX_TO_READ,
        ASSIGNED_ALONE,
    ),
    (
        ARR_006, 0,
        "`IFS` assigned on its own is reported.",
        PREFIX_TO_READ,
        ASSIGNED_ALONE,
    ),
    (
        ARR_006, 0,
        "`local IFS=...` and `declare IFS=...` are reported.",
        PREFIX_TO_READ,
        "local-ifs",
    ),
    (
        ARR_006, 0,
        "`declare IFS=` is reported.",
        PREFIX_TO_READ,
        "declare-ifs",
    ),
    (
        ARR_006, 0,
        "`IFS` as a prefix to a command other than `read` is reported.",
        PREFIX_TO_READ,
        "prefix-to-another-command",
    ),
    (
        ARR_006, 0,
        "`IFS` beside other prefix assignments on a `read` is accepted.",
        "prefix-to-read-with-other-assignments",
        ASSIGNED_ALONE,
    ),
    (
        ARR_006, 0,
        "Other variable names are not IFS.",
        "other-names",
        ASSIGNED_ALONE,
    ),
    (
        ARR_006, 0,
        "`IFS=` before `mapfile` or another command is reported, and `unset "
        "IFS` is not.",
        PREFIX_TO_READ,
        "ifs-before-other-commands",
    ),
    # FUN-001: positional parameters inside a function.
    (
        FUN_001, 0,
        "`local name=\"${1:?...}\"` is accepted.",
        LOCAL_ASSIGNMENTS,
        DIRECT_USE,
    ),
    (
        FUN_001, 0,
        "A positional parameter used directly is reported.",
        LOCAL_ASSIGNMENTS,
        DIRECT_USE,
    ),
    (
        FUN_001, 0,
        "A positional parameter assigned with a plain assignment is reported.",
        LOCAL_ASSIGNMENTS,
        "plain-assignment",
    ),
    (
        FUN_001, 0,
        "`$#` and `shift` in a function other than `main` are reported.",
        LOCAL_ASSIGNMENTS,
        "count-and-shift",
    ),
    (
        FUN_001, 0,
        "`$*` is reported; `\"$@\"` is allowed.",
        LOCAL_ASSIGNMENTS,
        "star-is-not-at",
    ),
    (
        FUN_001, 0,
        "A positional parameter inside a command substitution is reported.",
        LOCAL_ASSIGNMENTS,
        "arguments-inside-a-substitution",
    ),
    (
        FUN_001, 0,
        "A function nested in another is judged on its own.",
        LOCAL_ASSIGNMENTS,
        "functions-nested-in-a-function-are-their-own",
    ),
    (
        FUN_001, 0,
        "`main` may use its arguments anywhere.",
        "main-may-use-arguments-anywhere",
        DIRECT_USE,
    ),
    (
        FUN_001, 0,
        "`main`'s argument loop is accepted.",
        "main-reads-arguments",
        DIRECT_USE,
    ),
    (
        FUN_001, 0,
        "`$0` is not a positional parameter.",
        "zero-is-not-positional",
        DIRECT_USE,
    ),
    (
        FUN_001, 0,
        "The top level is not inside a function.",
        "top-level-is-not-a-function",
        DIRECT_USE,
    ),
    (
        FUN_001, 0,
        "Two parameters read on one `local` line are accepted.",
        "two-parameters-on-one-local-line",
        DIRECT_USE,
    ),
    # FUN-002: at most `max_function_params` positional parameters.
    (
        FUN_002, 0,
        "A function using four positional parameters is accepted.",
        FOUR,
        "five",
    ),
    (
        FUN_002, 0,
        "A function using five is reported.",
        FOUR,
        "five",
    ),
    (
        FUN_002, 0,
        "The highest number used counts, so `${9}` is nine parameters.",
        FOUR,
        "highest-number-counts",
    ),
    # FUN-003: a function is not named after a builtin or a listed
    # command.
    (
        FUN_003, 0,
        "A function named for a Bash builtin is reported.",
        ORDINARY_NAMES,
        "builtin-name",
    ),
    (
        FUN_003, 0,
        "A function named for a command in the portability table is reported.",
        ORDINARY_NAMES,
        "portability-table-name",
    ),
    (
        FUN_003, 0,
        "A function named for a command in the `Requires:` list is reported.",
        ORDINARY_NAMES,
        "requires-name",
    ),
    (
        FUN_003, 0,
        "A function defined with the `function` keyword is checked too.",
        ORDINARY_NAMES,
        "keyword-style-definition",
    ),
    (
        FUN_003, 0,
        "`Requires: none` names no commands.",
        "requires-none",
        "requires-name",
    ),
    (
        FUN_003, 0,
        "A script with no functions has nothing to check.",
        "no-functions",
        "builtin-name",
    ),
    # HDC-001: the delimiter is quoted unless the body contains an
    # expansion.
    (
        HDC_001, 0,
        "A quoted delimiter with no expansion in the body is accepted.",
        "quoted-without-expansion",
        UNQUOTED_WITHOUT_EXPANSION,
    ),
    (
        HDC_001, 0,
        "An unquoted delimiter with no expansion in the body is reported.",
        "quoted-without-expansion",
        UNQUOTED_WITHOUT_EXPANSION,
    ),
    (
        HDC_001, 0,
        "An unquoted delimiter with an expansion in the body is accepted.",
        "unquoted-with-expansion",
        UNQUOTED_WITHOUT_EXPANSION,
    ),
    (
        HDC_001, 0,
        "A command substitution or arithmetic in the body is an expansion.",
        "command-substitution-and-arithmetic-are-expansions",
        UNQUOTED_WITHOUT_EXPANSION,
    ),
    (
        HDC_001, 0,
        "A delimiter in double quotes counts as quoted.",
        "double-quoted-delimiter-counts-as-quoted",
        UNQUOTED_WITHOUT_EXPANSION,
    ),
    (
        HDC_001, 0,
        "A quoted body that contains `$` text is accepted.",
        "quoted-body-with-dollar-text-is-fine",
        UNQUOTED_WITHOUT_EXPANSION,
    ),
    (
        HDC_001, 0,
        "A script with no here-document has nothing to check.",
        "no-here-document",
        UNQUOTED_WITHOUT_EXPANSION,
    ),
    # HDC-002: no `<<-`.
    (
        HDC_002, 0,
        "A plain `<<` here-document is accepted.",
        PLAIN,
        STRIP_TABS,
    ),
    (
        HDC_002, 0,
        "`<<-` is reported.",
        PLAIN,
        STRIP_TABS,
    ),
    (
        HDC_002, 0,
        "Indented text inside the body is data and is accepted.",
        "indented-body-text-is-data",
        STRIP_TABS,
    ),
    (
        HDC_002, 0,
        "A closing delimiter that does not start at column 1 is reported.",
        PLAIN,
        "indented-closer",
    ),
    # HDC-003: the delimiter names the content in UPPER_SNAKE_CASE.
    (
        HDC_003, 0,
        "A delimiter that names the content, such as `USAGE`, is accepted.",
        NAMES_THE_CONTENT,
        EOF,
    ),
    (
        HDC_003, 0,
        "`EOF` is reported.",
        NAMES_THE_CONTENT,
        EOF,
    ),
    (
        HDC_003, 0,
        "Other generic words, such as `END` and `EOT`, are reported.",
        NAMES_THE_CONTENT,
        "generic-names",
    ),
    (
        HDC_003, 0,
        "A lower-case delimiter is reported.",
        NAMES_THE_CONTENT,
        "lower-case",
    ),
    (
        HDC_003, 0,
        "A double underscore is not snake case.",
        NAMES_THE_CONTENT,
        "double-underscore-is-not-snake-case",
    ),
    (
        HDC_003, 0,
        "Digits and single underscores are allowed.",
        "digits-and-underscores",
        EOF,
    ),
    (
        HDC_003, 0,
        "`EOL`, `TEXT`, `DATA`, `HEREDOC`, `HERE`, `DOC`, `STOP` and `MSG` "
        "are reported.",
        NAMES_THE_CONTENT,
        "the-other-generic-words",
    ),
    # HDC-004: a here-document has at most `max_heredoc_lines` lines.
    (
        HDC_004, 0,
        "A short here-document is accepted.",
        "short",
        TWENTY_ONE_LINES,
    ),
    (
        HDC_004, 0,
        "A here-document of twenty-one lines is reported.",
        "short",
        TWENTY_ONE_LINES,
    ),
    (
        HDC_004, 0,
        "A here-document of exactly twenty lines is accepted.",
        "exactly-twenty-lines",
        TWENTY_ONE_LINES,
    ),
    # HDC-005: a here-document is never the input of a shell.
    (
        HDC_005, 0,
        "A here-document feeding `cat` or `read` is accepted.",
        DATA,
        "bash",
    ),
    (
        HDC_005, 0,
        "A here-document feeding `bash` is reported.",
        DATA,
        "bash",
    ),
    (
        HDC_005, 0,
        "A here-document feeding `ssh` is reported.",
        DATA,
        "ssh",
    ),
    (
        HDC_005, 0,
        "A here-document feeding `eval` or `sudo sh` is reported.",
        DATA,
        "eval-and-sudo-sh",
    ),
    (
        HDC_005, 0,
        "A here-document piped into `sh` is reported.",
        DATA,
        "piped-to-sh",
    ),
    (
        HDC_005, 0,
        "A shell later in the same pipeline is reported.",
        DATA,
        "piped-into-a-shell-later-in-the-pipeline",
    ),
    (
        HDC_005, 0,
        "A here-document piped into another command is accepted.",
        "piped-to-something-else",
        "piped-to-sh",
    ),
]
