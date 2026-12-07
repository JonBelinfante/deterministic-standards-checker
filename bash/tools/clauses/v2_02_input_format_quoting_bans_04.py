# python-kind: library
"""Clauses for PRS, FMT, LAY, WSP, QUO and BAN, part 4."""

__all__ = ["CLAUSES"]

BAN_007 = "BAN-007"
BAN_008 = "BAN-008"
READ_WITH_R = "read-with-r"
BAN_009 = "BAN-009"
DOWNLOAD_TO_A_FILE = "download-to-a-file"
BAN_010 = "BAN-010"
ARRAY_INDICES = "array-indices"

CLAUSES = [
    (
        BAN_007, 0,
        "A loop over one quoted substitution is a single item and is "
        "accepted.",
        "loop-over-quoted-substitution",
        "loop-over-command-output",
    ),
    (
        BAN_007, 0,
        "A backtick list, `$(find ...)` and the unquoted item in `\"$(ls)\" "
        "$(ls)` are reported.",
        "loop-over-an-array",
        "backticks-find-and-mixed-lists",
    ),
    (
        BAN_007, 0,
        "A loop over a plain variable is not command output.",
        "variable-list-is-left-to-quo-001",
        "backticks-find-and-mixed-lists",
    ),
    (
        BAN_008, 0,
        "`read -r` is accepted.",
        READ_WITH_R,
        "read-without-r",
    ),
    (
        BAN_008, 0,
        "`read` without `-r` is reported.",
        READ_WITH_R,
        "read-without-r",
    ),
    (
        BAN_008, 0,
        "`read` with other options but not `-r` is reported.",
        READ_WITH_R,
        "read-with-other-option",
    ),
    (
        BAN_008, 0,
        "Option bundles that include `r` (`-rp`, `-ra`, `-rs`, `-sr`) are "
        "accepted.",
        "bundles-with-r",
        "other-options-without-r",
    ),
    (
        BAN_008, 0,
        "`-p`, `-a` and `-d` without `-r` are reported.",
        READ_WITH_R,
        "other-options-without-r",
    ),
    (
        BAN_008, 0,
        "`read` behind `command` is checked.",
        READ_WITH_R,
        "read-behind-command",
    ),
    (
        BAN_009, 0,
        "Downloading to a file is accepted.",
        DOWNLOAD_TO_A_FILE,
        "pipe-into-bash",
    ),
    (
        BAN_009, 0,
        "Piping into `bash` is reported.",
        DOWNLOAD_TO_A_FILE,
        "pipe-into-bash",
    ),
    (
        BAN_009, 0,
        "Piping into `sudo sh` is reported.",
        DOWNLOAD_TO_A_FILE,
        "pipe-into-sudo-sh",
    ),
    (
        BAN_009, 0,
        "`zsh`, `dash`, `ksh`, `env bash`, `sudo bash` and `bash -s -- x` "
        "are reported.",
        DOWNLOAD_TO_A_FILE,
        "other-shells",
    ),
    (
        BAN_009, 0,
        "`tee` and `python3` are not shell interpreters.",
        "other-pipe-targets",
        "other-shells",
    ),
    (
        BAN_009, 0,
        "A shell written with a path, such as `/bin/bash`, is reported.",
        DOWNLOAD_TO_A_FILE,
        "shell-written-with-a-path",
    ),
    (
        BAN_010, 0,
        "The list of indices `${!list[@]}` is not indirect expansion and is "
        "accepted.",
        ARRAY_INDICES,
        "indirect-expansion",
    ),
    (
        BAN_010, 0,
        "Indirect expansion `${!name}` is reported.",
        ARRAY_INDICES,
        "indirect-expansion",
    ),
    (
        BAN_010, 0,
        "`declare -n` is reported.",
        ARRAY_INDICES,
        "declare-nameref",
    ),
    (
        BAN_010, 0,
        "`local -n` is reported.",
        ARRAY_INDICES,
        "local-nameref",
    ),
    (
        BAN_010, 0,
        "`declare -nr`, `typeset -n`, `local -rn` and `readonly -n` are "
        "reported.",
        ARRAY_INDICES,
        "nameref-options",
    ),
    (
        BAN_010, 0,
        "`${!x*}`, `${!x@}`, `${!a[@]}` and `${!a[*]}` list names or indices "
        "and are accepted.",
        "name-lists-are-not-indirect",
        "nameref-options",
    ),
    (
        BAN_010, 0,
        "`${!x[0]}` reads a variable by name and is reported.",
        ARRAY_INDICES,
        "indirect-through-an-array-element",
    ),
    (
        "BAN-011", 0,
        "`command -v` is accepted.",
        "command-v",
        "which",
    ),
    (
        "BAN-011", 0,
        "`which` is reported.",
        "command-v",
        "which",
    ),
]
