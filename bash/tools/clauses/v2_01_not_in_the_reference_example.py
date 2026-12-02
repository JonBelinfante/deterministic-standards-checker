# python-kind: library
"""Clauses for the 24 rules that the reference example cannot show.

Version 2 clauses for the 24 rules that the standard's reference example
cannot exercise (decision 010).

Each row: rule, 0 (the number is taken from the order), what that part
of the rule text requires, a sample that must pass the rule, and a
sample that must fail it.
"""

__all__ = ["CLAUSES"]

BAN_012 = "BAN-012"
ECHO_LITERAL_TEXT = "echo-literal-text"
BAN_013 = "BAN-013"
RUN_A_SCRIPT = "run-a-script"
BASH_DASH_C = "bash-dash-c"
OPTIONS_AFTER_THE_SCRIPT = "options-after-the-script"
CFG_001 = "CFG-001"
FROM_ENVIRONMENT = "from-environment"
LITERAL_PASSWORDS = "literal-password"
ERR_005 = "ERR-005"
GUARDED = "guarded"
UNGUARDED = "unguarded"
FLO_006 = "FLO-006"
IF_ON_THE_COMMAND = "if-on-the-command"
TESTS_STATUS = "tests-status"
FLO_008 = "FLO-008"
BREAKS = "breaks"
NEVER_ENDS = "never-ends"
FLO_010 = "FLO-010"
NULLGLOB_FIRST = "nullglob-first"
NO_NULLGLOB = "no-nullglob"

CLAUSES = [
    # BAN-012: `echo` takes no options and only literal text.
    (
        BAN_012, 0,
        "An `echo` that prints an expansion is reported; `printf` is used "
        "instead.",
        ECHO_LITERAL_TEXT,
        "echo-with-expansion",
    ),
    (
        BAN_012, 0,
        "An `echo` that is given an option such as `-n` is reported.",
        ECHO_LITERAL_TEXT,
        "echo-with-option",
    ),
    (
        BAN_012, 0,
        "A bare `echo`, `echo \"text\"` and `echo \"\"` are accepted.",
        "literal-echo",
        "echo-with-expansion",
    ),
    (
        BAN_012, 0,
        "`echo -- x`, `echo \"-n\"` and `echo $(date)` are reported.",
        ECHO_LITERAL_TEXT,
        "dashes-dash-n-and-substitution",
    ),
    # BAN-013: no `sh -c` or `bash -c` with a command string.
    (
        BAN_013, 0,
        "`bash -c` followed by a command string is reported; running a "
        "script file with `bash` is not.",
        RUN_A_SCRIPT,
        BASH_DASH_C,
    ),
    (
        BAN_013, 0,
        "`sh` with `-c` combined with other options (`-lc`) is reported.",
        RUN_A_SCRIPT,
        "sh-with-combined-options",
    ),
    (
        BAN_013, 0,
        "`dash`, `zsh`, `ksh`, `env bash`, `-ec`, `--norc -c` and a command "
        "in a variable are reported.",
        RUN_A_SCRIPT,
        "other-ways-to-write-it",
    ),
    (
        BAN_013, 0,
        "A `-c` that comes after the script's name belongs to the script, "
        "not to the shell, and is not reported (decision 023).",
        OPTIONS_AFTER_THE_SCRIPT,
        BASH_DASH_C,
    ),
    (
        BAN_013, 0,
        "A script held in a variable (`bash \"${tool}\" -c x`) is the first "
        "word that is not an option, so what follows it is not reported.",
        OPTIONS_AFTER_THE_SCRIPT,
        BASH_DASH_C,
    ),
    (
        BAN_013, 0,
        "`--` ends the shell's options: a `-c` after it is not reported.",
        OPTIONS_AFTER_THE_SCRIPT,
        BASH_DASH_C,
    ),
    (
        BAN_013, 0,
        "A shell option that takes a value (`-o`, `+o`, `-O`, `--rcfile`, "
        "`--init-file`, also at the end of a bundle) does not make its value "
        "the script: a `-c` after it is still reported.",
        OPTIONS_AFTER_THE_SCRIPT,
        "options-that-take-a-value",
    ),
    # CFG-001: no literal value assigned to a secret-like name.
    (
        CFG_001, 0,
        "A non-empty literal assigned to a secret-like name is reported.",
        FROM_ENVIRONMENT,
        LITERAL_PASSWORDS,
    ),
    (
        CFG_001, 0,
        "A non-empty literal default, as in `${API_KEY:-abc}`, is reported.",
        FROM_ENVIRONMENT,
        "literal-default",
    ),
    (
        CFG_001, 0,
        "An empty value for a secret-like name is accepted.",
        "empty-value",
        LITERAL_PASSWORDS,
    ),
    (
        CFG_001, 0,
        "A value that comes from a command or another variable is accepted.",
        "value-from-a-command-or-variable",
        LITERAL_PASSWORDS,
    ),
    (
        CFG_001, 0,
        "A secret-like name is recognised in any letter case and inside a "
        "longer name.",
        "other-names",
        "mixed-case-and-longer-name",
    ),
    (
        CFG_001, 0,
        "The rule applies inside a function as well as at the top level.",
        FROM_ENVIRONMENT,
        "in-a-function",
    ),
    (
        CFG_001, 0,
        "`passwd`, `token`, `apikey`, `api_key`, `credential` and "
        "`private_key` in a name are reported.",
        FROM_ENVIRONMENT,
        "the-other-secret-names",
    ),
    (
        CFG_001, 0,
        "`export` and `declare` with a literal are reported as well as "
        "`readonly` and `local`.",
        FROM_ENVIRONMENT,
        "export-and-declare",
    ),
    # ERR-005: `rm -r` targets that contain a variable use `${var:?}`.
    (
        ERR_005, 0,
        "A target written `${dir}` in `rm -rf` is reported; `${dir:?}` is "
        "accepted.",
        GUARDED,
        UNGUARDED,
    ),
    (
        ERR_005, 0,
        "A target written `$dir` without braces is reported.",
        GUARDED,
        "plain-dollar",
    ),
    (
        ERR_005, 0,
        "`rm --recursive` is treated like `rm -r`, and targets after `--` "
        "are checked.",
        GUARDED,
        "long-option-and-separator",
    ),
    (
        ERR_005, 0,
        "`rm -r` behind a wrapper such as `sudo` is checked.",
        GUARDED,
        "sudo-rm",
    ),
    (
        ERR_005, 0,
        "Each unguarded target among several is reported, and a guarded one "
        "is not.",
        GUARDED,
        "several-targets",
    ),
    (
        ERR_005, 0,
        "A target with no variable in it is accepted, as is `rm` without "
        "`-r`.",
        "no-variable-or-not-recursive",
        UNGUARDED,
    ),
    (
        ERR_005, 0,
        "A literal path after `--` is not a variable and is accepted.",
        "literal-target-after-separator",
        UNGUARDED,
    ),
    (
        ERR_005, 0,
        "Commands other than `rm`, and `rm` without `-r`, are not checked.",
        "other-commands-and-plain-rm",
        UNGUARDED,
    ),
    (
        ERR_005, 0,
        "`rm -R` is treated like `rm -r`.",
        GUARDED,
        "capital-r",
    ),
    (
        ERR_005, 0,
        "`-r` bundled with other letters, as in `-fr`, is recognised.",
        GUARDED,
        "bundled-fr",
    ),
    (
        ERR_005, 0,
        "Only `${var:?}` guards: `${var:-x}` and `${var?}` are reported.",
        GUARDED,
        "only-the-colon-question-form-guards",
    ),
    (
        ERR_005, 0,
        "A word with a guarded and an unguarded variable is reported at the "
        "unguarded one.",
        GUARDED,
        "guarded-part-and-unguarded-part",
    ),
    (
        ERR_005, 0,
        "An array target is guarded as `${list[@]:?message}`; `${list[@]}` "
        "is reported (decision 023: the clean-up removes directories too).",
        "guarded-array",
        "unguarded-array",
    ),
    # FLO-006: `$?` is not tested.
    (
        FLO_006, 0,
        "`$?` tested in an `if` condition is reported; `if cmd; then` is "
        "accepted.",
        IF_ON_THE_COMMAND,
        TESTS_STATUS,
    ),
    (
        FLO_006, 0,
        "`$?` saved into a variable after other commands is reported.",
        IF_ON_THE_COMMAND,
        "saves-status-late",
    ),
    (
        FLO_006, 0,
        "`$?` used in arithmetic or written `${?}` is reported.",
        IF_ON_THE_COMMAND,
        "arithmetic-and-braces",
    ),
    (
        FLO_006, 0,
        "`$?` in the first statement of a function that a `trap` names is "
        "accepted.",
        "trap-handler-reads-status",
        "not-the-first-line-of-the-handler",
    ),
    (
        FLO_006, 0,
        "A handler named inside a quoted trap string counts as a function "
        "that a `trap` calls.",
        "handler-named-inside-a-trap-string",
        "saves-status-late",
    ),
    (
        FLO_006, 0,
        "A script that never reads `$?` is not affected.",
        "no-status-used",
        TESTS_STATUS,
    ),
    (
        FLO_006, 0,
        "`echo \"$?\"`, `(( $? != 0 ))` and `|| y=$?` are reported.",
        IF_ON_THE_COMMAND,
        "other-ways-to-read-the-status",
    ),
    (
        FLO_006, 0,
        "In `runtime.sh` the functions `on_error` and `cleanup` read the "
        "status the traps in the importing script pass on.",
        "runtime",
        TESTS_STATUS,
    ),
    # FLO-008: `while true`, `while :` and `until false` must be able to
    # end.
    (
        FLO_008, 0,
        "A `while true` loop with no `break`, `return` or `exit` is reported.",
        BREAKS,
        NEVER_ENDS,
    ),
    (
        FLO_008, 0,
        "An `until false` loop with no way out is reported.",
        BREAKS,
        "until-false",
    ),
    (
        FLO_008, 0,
        "A `break` that belongs to an inner loop does not end the outer one.",
        BREAKS,
        "break-belongs-to-inner-loop",
    ),
    (
        FLO_008, 0,
        "A `return` inside the loop is a way out.",
        "returns",
        NEVER_ENDS,
    ),
    (
        FLO_008, 0,
        "An `exit` inside a nested loop is a way out of the whole script.",
        "exit-inside-a-nested-loop",
        NEVER_ENDS,
    ),
    (
        FLO_008, 0,
        "A `break` inside a `case` in the loop is a way out.",
        "break-in-a-case-in-the-loop",
        NEVER_ENDS,
    ),
    (
        FLO_008, 0,
        "A loop with a real condition is not covered by the rule.",
        "ordinary-loop",
        NEVER_ENDS,
    ),
    (
        FLO_008, 0,
        "An `until` loop with a real condition is not covered either.",
        "until-with-a-real-condition",
        "until-false",
    ),
    (
        FLO_008, 0,
        "A `while :` loop with no way out is reported.",
        BREAKS,
        "while-colon",
    ),
    # FLO-010: a `for` loop over a glob needs `shopt -s nullglob` set
    # earlier.
    (
        FLO_010, 0,
        "A `for` loop over `*.log` is reported when `nullglob` has not been "
        "set.",
        NULLGLOB_FIRST,
        NO_NULLGLOB,
    ),
    (
        FLO_010, 0,
        "`nullglob` set after the loop does not count; it must come earlier.",
        NULLGLOB_FIRST,
        "set-too-late",
    ),
    (
        FLO_010, 0,
        "`shopt -u nullglob` does not count as setting it.",
        NULLGLOB_FIRST,
        "unset-does-not-count",
    ),
    (
        FLO_010, 0,
        "A `?` glob is reported as well as `*`.",
        NULLGLOB_FIRST,
        "question-mark-glob",
    ),
    (
        FLO_010, 0,
        "A bracket glob such as `[ab].txt` is reported.",
        NULLGLOB_FIRST,
        "question-mark-and-bracket-globs",
    ),
    (
        FLO_010, 0,
        "A list of plain words is not a glob and needs no `nullglob`.",
        "no-glob",
        NO_NULLGLOB,
    ),
    (
        FLO_010, 0,
        "A quoted glob is plain text and needs no `nullglob`.",
        "quoted-glob",
        NO_NULLGLOB,
    ),
    (
        FLO_010, 0,
        "`nullglob` named among other options of one `shopt` command counts.",
        "nullglob-among-other-options",
        NO_NULLGLOB,
    ),
    (
        FLO_010, 0,
        "A later `shopt -u nullglob` cancels an earlier `shopt -s nullglob`, "
        "so the loop is reported.",
        NULLGLOB_FIRST,
        "set-then-unset",
    ),
    (
        FLO_010, 0,
        "Setting `nullglob` again after an unset counts.",
        "set-again-after-unset",
        "set-then-unset",
    ),
    (
        FLO_010, 0,
        "\"Earlier\" is by position in the file: a `shopt -s nullglob` "
        "inside an earlier function counts.",
        "set-in-an-earlier-function",
        NO_NULLGLOB,
    ),
    (
        FLO_010, 0,
        "\"Earlier\" is by position in the file: a `shopt -s nullglob` "
        "inside an earlier branch counts.",
        "set-in-an-earlier-branch",
        NO_NULLGLOB,
    ),
]
