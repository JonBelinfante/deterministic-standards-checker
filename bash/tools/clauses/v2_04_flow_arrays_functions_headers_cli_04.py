# python-kind: library
"""Clauses for PIP, FLO, ARR, FUN, HDC, HDR, REQ and CLI, part 4."""

__all__ = ["CLAUSES"]

HDR_001 = "HDR-001"
ENV_BASH = "env-bash"
HDR_002 = "HDR-002"
EXECUTABLE = "executable"
NOT_DECLARED = "not-declared"
HDR_003 = "HDR-003"
PURPOSE = "purpose"
MISSING = "missing"
HDR_004 = "HDR-004"
COMPLETE_AND_IN_ORDER = "complete-and-in-order"
NO_USAGE_OR_EXIT_CODES = "no-usage-or-exit-codes"
HDR_005 = "HDR-005"
ORDINARY_COMMENTS = "ordinary-comments"
SHELLCHECK_DISABLE = "shellcheck-disable"
REQ_001 = "REQ-001"
SORTED_LIST = "sorted-list"
UNSORTED = "unsorted"
REQ_002 = "REQ-002"
ALL_LISTED = "all-listed"
NOT_LISTED = "not-listed"
REQ_003 = "REQ-003"
ALL_USED = "all-used"
NEVER_RUN = "never-run"

CLAUSES = [
    (
        "HDC-005", 0,
        "`dash`, `zsh`, `ksh` and `ash` fed by a here-document are reported.",
        "data",
        "the-other-shells",
    ),
    # HDR-001: the first line is the shebang.
    (
        HDR_001, 0,
        "`#!/usr/bin/env bash` as the first line is accepted.",
        ENV_BASH,
        "bin-bash",
    ),
    (
        HDR_001, 0,
        "`#!/bin/bash` is reported.",
        ENV_BASH,
        "bin-bash",
    ),
    (
        HDR_001, 0,
        "A missing shebang is reported.",
        ENV_BASH,
        "no-shebang",
    ),
    (
        HDR_001, 0,
        "A trailing space after the shebang is reported.",
        ENV_BASH,
        "trailing-space-is-not-exact",
    ),
    (
        HDR_001, 0,
        "A library has no shebang; one that has is reported.",
        "library-without-shebang",
        "library-with-shebang",
    ),
    # HDR-002: the header declares the script kind.
    (
        HDR_002, 0,
        "`script-kind: executable` is accepted.",
        EXECUTABLE,
        NOT_DECLARED,
    ),
    (
        HDR_002, 0,
        "`script-kind: library` is accepted.",
        "library",
        NOT_DECLARED,
    ),
    (
        HDR_002, 0,
        "A header with no kind is reported.",
        EXECUTABLE,
        NOT_DECLARED,
    ),
    (
        HDR_002, 0,
        "Any other kind is reported.",
        EXECUTABLE,
        "other-kind",
    ),
    (
        HDR_002, 0,
        "A kind with extra words after it is reported.",
        EXECUTABLE,
        "value-with-trailing-text",
    ),
    (
        HDR_002, 0,
        "The kind is case-sensitive: `Executable` is reported.",
        EXECUTABLE,
        "kind-in-capitals",
    ),
    (
        HDR_002, 0,
        "A declaration after the first statement is not part of the header.",
        EXECUTABLE,
        "declaration-after-the-first-statement-does-not-count",
    ),
    # HDR-003: the header has a Purpose line.
    (
        HDR_003, 0,
        "A `Purpose:` line with text is accepted.",
        PURPOSE,
        MISSING,
    ),
    (
        HDR_003, 0,
        "A missing `Purpose:` line is reported.",
        PURPOSE,
        MISSING,
    ),
    (
        HDR_003, 0,
        "An empty `Purpose:` line is reported.",
        PURPOSE,
        "empty",
    ),
    (
        HDR_003, 0,
        "A blank line after the shebang does not end the header search.",
        "purpose-inside-the-header-block-only",
        MISSING,
    ),
    # HDR-004: executables have Usage and Exit codes, and the lines are
    # in order.
    (
        HDR_004, 0,
        "A complete header in the right order is accepted.",
        COMPLETE_AND_IN_ORDER,
        NO_USAGE_OR_EXIT_CODES,
    ),
    (
        HDR_004, 0,
        "An executable with no `Usage:` and no `Exit codes:` line is "
        "reported for each.",
        COMPLETE_AND_IN_ORDER,
        NO_USAGE_OR_EXIT_CODES,
    ),
    (
        HDR_004, 0,
        "A line out of order is reported.",
        COMPLETE_AND_IN_ORDER,
        "out-of-order",
    ),
    (
        HDR_004, 0,
        "Each line that comes too late is reported.",
        COMPLETE_AND_IN_ORDER,
        "each-late-field-is-reported",
    ),
    (
        HDR_004, 0,
        "`Requires:` between `Usage:` and `Exit codes:` is in order.",
        "requires-between-usage-and-exit-codes",
        "out-of-order",
    ),
    (
        HDR_004, 0,
        "A library needs no `Usage:` or `Exit codes:` line.",
        "library-needs-no-usage",
        NO_USAGE_OR_EXIT_CODES,
    ),
    (
        HDR_004, 0,
        "A library's `Depends:` line comes after `Requires:` and before "
        "`Exit codes:` (decision 023).",
        "depends-after-requires",
        "depends-before-requires",
    ),
    (
        HDR_004, 0,
        "`Interactive:` after `script-kind:` and before `Purpose:` is in "
        "order (decision 030).",
        "interactive-in-order",
        "interactive-after-purpose",
    ),
    # HDR-005: no suppression comments.
    (
        HDR_005, 0,
        "Ordinary comments are accepted.",
        ORDINARY_COMMENTS,
        SHELLCHECK_DISABLE,
    ),
    (
        HDR_005, 0,
        "`# shellcheck disable=` is reported.",
        ORDINARY_COMMENTS,
        SHELLCHECK_DISABLE,
    ),
    (
        HDR_005, 0,
        "`# noqa` after code is reported.",
        ORDINARY_COMMENTS,
        "noqa-after-code",
    ),
    (
        HDR_005, 0,
        "Suppression comments for other tools are reported.",
        ORDINARY_COMMENTS,
        "other-tools",
    ),
    (
        HDR_005, 0,
        "`fmt: skip`, `checkov:skip`, `trivy:ignore`, `lint: disable` and "
        "`eslint-disable` are reported.",
        ORDINARY_COMMENTS,
        "other-markers",
    ),
    (
        HDR_005, 0,
        "The markers are recognised in any letter case.",
        ORDINARY_COMMENTS,
        "any-letter-case",
    ),
    (
        HDR_005, 0,
        "The same text inside a string is not a comment.",
        "text-in-a-string-is-not-a-comment",
        SHELLCHECK_DISABLE,
    ),
    (
        HDR_005, 0,
        "A script with no comments has nothing to check.",
        "no-comments",
        SHELLCHECK_DISABLE,
    ),
    # REQ-001: the Requires line.
    (
        REQ_001, 0,
        "A sorted list of command names is accepted.",
        SORTED_LIST,
        UNSORTED,
    ),
    (
        REQ_001, 0,
        "`Requires: none` is accepted.",
        "none",
        UNSORTED,
    ),
    (
        REQ_001, 0,
        "A missing `Requires:` line is reported.",
        SORTED_LIST,
        MISSING,
    ),
    (
        REQ_001, 0,
        "An empty `Requires:` line is reported.",
        SORTED_LIST,
        "empty",
    ),
    (
        REQ_001, 0,
        "A list that is not in alphabetical order is reported.",
        SORTED_LIST,
        UNSORTED,
    ),
    (
        REQ_001, 0,
        "Commas between names are reported.",
        SORTED_LIST,
        "commas",
    ),
    (
        REQ_001, 0,
        "A repeated name is reported.",
        SORTED_LIST,
        "repeated-name",
    ),
    (
        REQ_001, 0,
        "`none` together with other names is reported.",
        SORTED_LIST,
        "none-with-others",
    ),
    (
        REQ_001, 0,
        "Names with digits and dots, such as `python3`, are accepted.",
        "names-with-digits-and-dots",
        UNSORTED,
    ),
    (
        REQ_001, 0,
        "The order is byte order, not locale order: `Zcat awk` is accepted "
        "and `awk Zcat` is reported.",
        "byte-order-not-locale-order",
        "byte-order-reversed",
    ),
    # REQ-002: every external command is listed.
    (
        REQ_002, 0,
        "A script that lists every command it runs is accepted.",
        ALL_LISTED,
        NOT_LISTED,
    ),
    (
        REQ_002, 0,
        "A command that is run but not listed is reported.",
        ALL_LISTED,
        NOT_LISTED,
    ),
    (
        REQ_002, 0,
        "A command behind `sudo` or `env` is found.",
        ALL_LISTED,
        "through-sudo-and-env",
    ),
    (
        REQ_002, 0,
        "A command behind a chain of wrappers, such as `nohup nice time "
        "make`, is found.",
        ALL_LISTED,
        "through-a-chain-of-wrappers",
    ),
    (
        REQ_002, 0,
        "A command is reported once, however often it is run.",
        ALL_LISTED,
        "each-command-is-reported-once",
    ),
    (
        REQ_002, 0,
        "Commands inside substitutions and conditions are found.",
        ALL_LISTED,
        "substitution-and-condition",
    ),
    (
        REQ_002, 0,
        "Builtins, functions defined in the file, and names used only as "
        "arguments are not external commands.",
        "arguments-and-functions-are-not-commands",
        NOT_LISTED,
    ),
    (
        REQ_002, 0,
        "A call into an imported library, `stem::function`, is not an "
        "external command.",
        "library-calls-are-not-external",
        "call-without-an-import",
    ),
    (
        REQ_002, 0,
        "A `stem::function` call whose library is not imported is an "
        "external command and is reported.",
        ALL_LISTED,
        "call-without-an-import",
    ),
    (
        REQ_002, 0,
        "In a library, a call to another library's `stem::function` is not "
        "an external command; LIB-003 asks the library to declare it "
        "(decision 023).",
        "a-library-calls-another-library",
        NOT_LISTED,
    ),
    (
        REQ_002, 0,
        "In a library, a call to `log`, `die` or another function the "
        "runtime library supplies is not an external command: the importing "
        "script supplies it (decision 023).",
        "a-library-calls-log-and-die",
        NOT_LISTED,
    ),
    (
        REQ_002, 0,
        "Text in a `trap` string is not a command run here.",
        "trap-text-is-not-a-command-run-here",
        NOT_LISTED,
    ),
    (
        REQ_002, 0,
        "Without a `Requires:` line the rule waits for REQ-001.",
        "without-a-requires-line-the-rule-waits-for-req-001",
        NOT_LISTED,
    ),
    # REQ-003: every listed command is used.
    (
        REQ_003, 0,
        "A list in which every command is run is accepted.",
        ALL_USED,
        NEVER_RUN,
    ),
    (
        REQ_003, 0,
        "A command that is listed but never run is reported.",
        ALL_USED,
        NEVER_RUN,
    ),
    (
        REQ_003, 0,
        "A command that appears only as text is not run.",
        ALL_USED,
        "only-mentioned",
    ),
    (
        REQ_003, 0,
        "A name used only after `xargs` counts as used.",
        "xargs-name-counts-as-used",
        NEVER_RUN,
    ),
    (
        REQ_003, 0,
        "A name used only after `-execdir`, `-ok` or `-okdir` counts as used.",
        "find-execdir-ok-and-okdir",
        NEVER_RUN,
    ),
    (
        REQ_003, 0,
        "`none` lists nothing, so nothing is unused.",
        "none-is-never-unused",
        NEVER_RUN,
    ),
    (
        REQ_003, 0,
        "Without a `Requires:` line the rule waits for REQ-001.",
        "no-requires-line",
        NEVER_RUN,
    ),
    # CLI-001: `-h` and `--help` call `usage`.
    (
        "CLI-001", 0,
        "In the loop form, `usage` then `return 0` is accepted.",
        "loop-form",
        "exit-zero",
    ),
]
