# python-kind: library
"""Clauses of v2_01_not_in_the_reference_example, part 2."""

__all__ = ["CLAUSES"]

FLO_010 = "FLO-010"
FMT_006 = "FMT-006"
TWO_ARGUMENTS_ON_A_LINE = "two-arguments-on-a-line"
OBS_006 = "OBS-006"
WORK_FUNCTION_LOGS = "work-function-logs"
WORK_FUNCTION_SILENT = "work-function-silent"
PLT_002 = "PLT-002"
DETECT_PLATFORM = "detect-platform"
UNAME_ELSEWHERE = "uname-elsewhere"
PLT_004 = "PLT-004"
PREFIXED_OR_RELATIVE = "prefixed-or-relative"
BARE_PATH_ARGUMENT = "bare-path-argument"
PLT_005 = "PLT-005"
HARD_LINK_AND_COPY = "hard-link-and-copy"
SYMBOLIC = "symbolic"
REQ_004 = "REQ-004"
AFTER_THE_LOOP = "after-the-loop"
DIFFERENT_LIST = "different-list"

CLAUSES = [
    (
        FLO_010, 0,
        "`set -o nullglob` is not `shopt -s nullglob` and does not count.",
        "nullglob-first",
        "set-o-nullglob-does-not-count",
    ),
    (
        FLO_010, 0,
        "A glob after a quoted prefix, such as `\"${LOG_DIR}\"/*.log`, is "
        "still a glob and is reported.",
        "quoted-glob",
        "glob-after-a-quoted-prefix",
    ),
    (
        FLO_010, 0,
        "Only a `for` loop is covered: a glob assigned to an array is not.",
        "glob-in-an-array",
        "no-nullglob",
    ),
    # FMT-006: a wrapped command has one argument on each continuation
    # line.
    (
        FMT_006, 0,
        "Each continuation line holds one argument.",
        "one-argument-per-line",
        TWO_ARGUMENTS_ON_A_LINE,
    ),
    (
        FMT_006, 0,
        "An option and its value may share a continuation line.",
        "option-and-value-share-a-line",
        TWO_ARGUMENTS_ON_A_LINE,
    ),
    (
        FMT_006, 0,
        "An option, its value and a further argument on one line are "
        "reported.",
        "option-and-value-share-a-line",
        "option-value-and-another-argument",
    ),
    (
        FMT_006, 0,
        "A command written on one line is not wrapped, so the rule has "
        "nothing to check.",
        "not-wrapped",
        TWO_ARGUMENTS_ON_A_LINE,
    ),
    # OBS-006: each work function that `main` calls logs an INFO line
    # when it starts.
    (
        OBS_006, 0,
        "A work function whose first command is not `log INFO` is reported.",
        WORK_FUNCTION_LOGS,
        WORK_FUNCTION_SILENT,
    ),
    (
        OBS_006, 0,
        "A work function called from inside a loop in `main` is still a work "
        "function.",
        WORK_FUNCTION_LOGS,
        "work-function-called-in-a-loop",
    ),
    (
        OBS_006, 0,
        "The message of the `log INFO` line must be a literal, not an "
        "expansion.",
        WORK_FUNCTION_LOGS,
        "message-must-be-literal",
    ),
    (
        OBS_006, 0,
        "`usage` and functions named `check_...` are not work functions.",
        "excluded-names",
        WORK_FUNCTION_SILENT,
    ),
    (
        OBS_006, 0,
        "Functions named `require_...` are not work functions.",
        "require-function-excluded",
        WORK_FUNCTION_SILENT,
    ),
    (
        OBS_006, 0,
        "A function that `main` does not call is not a work function.",
        "function-not-called-by-main",
        WORK_FUNCTION_SILENT,
    ),
    (
        OBS_006, 0,
        "A work function called from an `if` condition is checked.",
        WORK_FUNCTION_LOGS,
        "work-function-called-from-a-condition",
    ),
    (
        OBS_006, 0,
        "The level must be `INFO`: `log WARN` first is reported.",
        WORK_FUNCTION_LOGS,
        "warn-instead-of-info",
    ),
    (
        OBS_006, 0,
        "`log INFO` must be the first command: as the second it is reported.",
        WORK_FUNCTION_LOGS,
        "log-is-the-second-command",
    ),
    (
        OBS_006, 0,
        "`local` lines before `log INFO` are allowed.",
        "local-lines-then-log",
        "log-is-the-second-command",
    ),
    # PLT-002: platform detection lives only in `detect_platform`.
    (
        PLT_002, 0,
        "`uname` used outside `detect_platform` is reported.",
        DETECT_PLATFORM,
        UNAME_ELSEWHERE,
    ),
    (
        PLT_002, 0,
        "`$OSTYPE` read outside `detect_platform` is reported.",
        DETECT_PLATFORM,
        "ostype-elsewhere",
    ),
    (
        PLT_002, 0,
        "`$MSYSTEM` read outside `detect_platform` is reported.",
        DETECT_PLATFORM,
        "msystem",
    ),
    (
        PLT_002, 0,
        "`detect_platform` itself may use `uname`.",
        "detector-may-use-uname",
        UNAME_ELSEWHERE,
    ),
    (
        PLT_002, 0,
        "`detect_platform` must print `linux`, `macos`, `windows` or "
        "`unknown`; any other answer is reported.",
        DETECT_PLATFORM,
        "other-answer",
    ),
    (
        PLT_002, 0,
        "Testing the result of `detect_platform` directly inside `[[ ]]` is "
        "reported; `case` is used instead.",
        DETECT_PLATFORM,
        "testing-the-detector-directly",
    ),
    (
        PLT_002, 0,
        "A script that never detects the platform has nothing to check.",
        "no-detection-at-all",
        UNAME_ELSEWHERE,
    ),
    (
        PLT_002, 0,
        "Branching on the result with `case \"$(detect_platform)\"` is "
        "accepted.",
        "case-on-the-result",
        "testing-the-detector-directly",
    ),
    # PLT-004: native Windows tools need MSYS_NO_PATHCONV=1 for a
    # literal path starting with `/`.
    (
        PLT_004, 0,
        "A literal path starting with `/` passed to `docker` is reported "
        "without the prefix.",
        PREFIXED_OR_RELATIVE,
        BARE_PATH_ARGUMENT,
    ),
    (
        PLT_004, 0,
        "The same applies to the other native tools; `kubectl` is shown.",
        PREFIXED_OR_RELATIVE,
        "kubectl-path",
    ),
    (
        PLT_004, 0,
        "The prefix must be exactly `MSYS_NO_PATHCONV=1`; "
        "`MSYS_NO_PATHCONV=0` is reported.",
        PREFIXED_OR_RELATIVE,
        "pathconv-zero",
    ),
    (
        PLT_004, 0,
        "Several paths on one command give one finding for that command.",
        PREFIXED_OR_RELATIVE,
        "two-paths-one-finding",
    ),
    (
        PLT_004, 0,
        "Commands that are not native Windows tools are not checked.",
        "other-tool",
        BARE_PATH_ARGUMENT,
    ),
    (
        PLT_004, 0,
        "A relative path, or a path built from a variable, is not a literal "
        "starting with `/`.",
        "relative-and-variable",
        BARE_PATH_ARGUMENT,
    ),
    (
        PLT_004, 0,
        "A tool run through `sudo` is checked as the tool.",
        PREFIXED_OR_RELATIVE,
        "through-sudo",
    ),
    (
        PLT_004, 0,
        "A quoted literal path is still a literal starting with `/`.",
        PREFIXED_OR_RELATIVE,
        "quoted-path",
    ),
    (
        PLT_004, 0,
        "The prefix may stand among other assignments on the command.",
        "prefix-among-other-assignments",
        BARE_PATH_ARGUMENT,
    ),
    (
        PLT_004, 0,
        "An earlier `export MSYS_NO_PATHCONV=1` is not the prefix and does "
        "not count.",
        PREFIXED_OR_RELATIVE,
        "export-does-not-count",
    ),
    (
        PLT_004, 0,
        "`env MSYS_NO_PATHCONV=1 docker ...` is not the prefix and does not "
        "count.",
        PREFIXED_OR_RELATIVE,
        "env-does-not-count",
    ),
    (
        PLT_004, 0,
        "The value must be exactly `1`: a quoted `\"1\"` does not count.",
        PREFIXED_OR_RELATIVE,
        "quoted-one-is-not-exact",
    ),
    (
        PLT_004, 0,
        "A path written with a doubled slash (`//bin/sh`) still starts with "
        "`/` and is reported.",
        PREFIXED_OR_RELATIVE,
        "double-slash-is-reported",
    ),
    (
        PLT_004, 0,
        "A path after `=` in an option (`--entrypoint=/bin/sh`) does not "
        "start the argument and is outside the rule.",
        "option-with-equals-is-outside",
        BARE_PATH_ARGUMENT,
    ),
    (
        PLT_004, 0,
        "`az`, `aws`, `gcloud` and `terraform` are checked like `docker`.",
        PREFIXED_OR_RELATIVE,
        "the-other-native-tools",
    ),
    # PLT-005: no `ln -s`.
    (
        PLT_005, 0,
        "`ln -s` is reported.",
        HARD_LINK_AND_COPY,
        SYMBOLIC,
    ),
    (
        PLT_005, 0,
        "`-s` inside a bundle of options, as in `-sf`, is reported.",
        HARD_LINK_AND_COPY,
        "bundled-flags",
    ),
    (
        PLT_005, 0,
        "`ln --symbolic` is reported.",
        HARD_LINK_AND_COPY,
        "long-option",
    ),
    (
        PLT_005, 0,
        "The words `ln -s` written as text are not a command.",
        "text-only",
        SYMBOLIC,
    ),
    (
        PLT_005, 0,
        "`ln -s` run through `sudo` is reported.",
        HARD_LINK_AND_COPY,
        "through-sudo",
    ),
    (
        PLT_005, 0,
        "`ln -s` run through `command` is reported.",
        HARD_LINK_AND_COPY,
        "through-command",
    ),
    (
        PLT_005, 0,
        "`ln -s` inside a function is reported.",
        HARD_LINK_AND_COPY,
        "inside-a-function",
    ),
    (
        PLT_005, 0,
        "After `--` every word is a file name: `ln -- -s b` is not an option.",
        "after-double-dash",
        SYMBOLIC,
    ),
    (
        PLT_005, 0,
        "A command written with a path, such as `/bin/ln`, is not recognised "
        "as `ln` and is outside the rule.",
        "path-qualified-command-is-outside",
        SYMBOLIC,
    ),
    (
        PLT_005, 0,
        "`cp -s` is not `ln` and is outside the rule.",
        "cp-symbolic-is-outside",
        SYMBOLIC,
    ),
    # REQ-004: `main` starts with `require_commands` and exactly the
    # `Requires:` list.
    (
        REQ_004, 0,
        "`require_commands` with the listed commands, straight after the "
        "argument loop, its check of the positional arguments and "
        "`check_environment`, is accepted.",
        AFTER_THE_LOOP,
        DIFFERENT_LIST,
    ),
    (
        REQ_004, 0,
        "With no `check_environment` and no check of the arguments, the call "
        "may follow the loop directly.",
        "straight-after-the-loop",
        DIFFERENT_LIST,
    ),
    (
        REQ_004, 0,
        "A list that differs from the `Requires:` line is reported.",
        AFTER_THE_LOOP,
        DIFFERENT_LIST,
    ),
    (
        REQ_004, 0,
        "The same names in another order are reported.",
        AFTER_THE_LOOP,
        "same-names-in-another-order",
    ),
    (
        REQ_004, 0,
        "An extra name in the call is reported.",
        AFTER_THE_LOOP,
        "an-extra-name",
    ),
    (
        REQ_004, 0,
        "A call before the argument loop is reported: `--help` must work "
        "when a tool is missing.",
        AFTER_THE_LOOP,
        "before-the-loop",
    ),
    (
        REQ_004, 0,
        "Any statement between the loop and the call, other than the check "
        "of the positional arguments and `check_environment`, is reported.",
        AFTER_THE_LOOP,
        "another-call-between",
    ),
    (
        REQ_004, 0,
        "A `main` with no argument loop has no place for the call and is "
        "reported.",
        AFTER_THE_LOOP,
        "no-argument-loop",
    ),
    (
        REQ_004, 0,
        "Quoted command names are the same as unquoted ones.",
        "quoted-names",
        DIFFERENT_LIST,
    ),
    (
        REQ_004, 0,
        "A `Requires: none` line goes with a `require_commands` call that "
        "has no arguments.",
        "none-list-without-arguments",
        DIFFERENT_LIST,
    ),
    (
        REQ_004, 0,
        "A script with no `main` is left to STX-003.",
        "no-main",
        DIFFERENT_LIST,
    ),
]
