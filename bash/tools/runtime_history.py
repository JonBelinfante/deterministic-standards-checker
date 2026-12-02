# python-kind: library
"""The text of the runtime blocks that earlier versions had.

These are for `tools/use_runtime.py --refresh`. A script, or a copy of
`runtime.sh`, that holds one of these blocks exactly can be brought up
to the current text by the tool. Each entry is the lines of code of the
block, as the checker compares them: comments and blank lines left out,
each line trimmed.

Add a new entry when a canonical block changes: copy the lines of the
block here, under the standard version that last had that text, before
changing `bashcheck/canonical.py`. A block that did not change between
versions is listed once, under the first version that had it.

Version 6 is the text of release 0.5.0 (decision 023). Labels such as
"7.draft-4" are states that version 7 passed through while it was built
on a branch (decision 024). No release had them. They are kept so that
the files of the repository, which were rewritten at that step, can be
brought on to the next one, and can be deleted once nothing carries
them.
"""

__all__ = ["KNOWN"]

LOG = "log() {"
LOCAL_LEVEL_1_LEVEL_REQUIRED = "local level=\"${1:?level required}\""
LOCAL_MESSAGE_2_MESSAGE_REQUIRED = "local message=\"${2:?message required}\""
LOCAL_NOW_EPOCHREALTIME = "local now=\"${EPOCHREALTIME}\""
LOCAL_FRACTION_NOW = "local fraction=\"${now#*[.,]}\""
LOCAL_STAMP = "local stamp"
LOCAL_LINE = "local line"
TZ_UTC_PRINTF_V_STAMP_Y_M_DT_H_M_S = (
    "TZ=UTC printf -v stamp '%(%Y-%m-%dT%H:%M:%S)T' \"${now%%[.,]*}\""
)
LINE_STAMP_FRACTION_0_3_Z_LEVEL_ME = (
    "line=\"${stamp}.${fraction:0:3}Z ${level} ${message}\""
)
IF_N_RUN_LOG_THEN = "if [[ -n \"${RUN_LOG}\" ]]; then"
PRINTF_S_N_LINE_RUN_LOG = "printf '%s\\n' \"${line}\" >> \"${RUN_LOG}\""
FI = "fi"
IF_LEVEL_INFO_THEN = "if [[ \"${level}\" != 'INFO' ]]; then"
PRINTF_S_S_N_SCRIPT_NAME_LINE_2 = (
    "printf '%s: %s\\n' \"${SCRIPT_NAME}\" \"${line}\" >&2"
)
CLOSE_BRACE = "}"
DIE = "die() {"
LOCAL_STATUS_1_STATUS_REQUIRED = "local status=\"${1:?status required}\""
LOG_ERROR_MESSAGE = "log ERROR \"${message}\""
EXIT_STATUS = "exit \"${status}\""
ON_ERROR = "on_error() {"
LOCAL_STATUS = "local status=\"${?}\""
LOCAL_LINE_NO_1_LINE_REQUIRED = "local line_no=\"${1:?line required}\""
LOCAL_COMMAND_TEXT_2_COMMAND_REQUI = (
    "local command_text=\"${2:?command required}\""
)
LOCAL_WHERE_FUNCNAME_1_MAIN = "local where=\"${FUNCNAME[1]:-main}\""
LOG_ERROR_FAILED_STATUS_STATUS_AT = (
    "log ERROR \"failed (status ${status}) at line ${line_no} in ${where}: "
    "${command_text}\""
)
REQUIRE_COMMANDS = "require_commands() {"
LOCAL_CMD = "local cmd"
FOR_CMD_IN_DO = "for cmd in \"$@\"; do"
COMMAND_V_CMD_DEV_NULL_DIE_1_MISSI = (
    "command -v \"${cmd}\" > /dev/null || die 1 \"missing required command: "
    "${cmd}\""
)
DONE = "done"
REQUIRE_INTEGER = "require_integer() {"
LOCAL_NAME_1_NAME_REQUIRED = "local name=\"${1:?name required}\""
LOCAL_VALUE_2_VALUE_REQUIRED = "local value=\"${2:?value required}\""
IF_VALUE_INTEGER_PATTERN_THEN = (
    "if [[ ! \"${value}\" =~ ${INTEGER_PATTERN} ]]; then"
)
DIE_2_NAME_MUST_BE_A_WHOLE_NUMBER = (
    "die 2 \"${name} must be a whole number, got: ${value}\""
)
START_RUN_LOG = "start_run_log() {"
FOR_CMD_IN_DATE_MKTEMP_DO = "for cmd in date mktemp; do"
STAMP_DATE_U_Y_M_DT_H_M_SZ = "stamp=\"$(date -u +%Y%m%dT%H%M%SZ)\""
RUN_LOG_MKTEMP_RUN_LOG_DIR_SCRIPT = (
    "RUN_LOG=\"$(mktemp \"${RUN_LOG_DIR}/${SCRIPT_NAME}-${stamp}.XXXXXX\")\""
)
LOG_INFO_STARTED_SCRIPT_NAME = "log INFO \"started ${SCRIPT_NAME}\""
CLEANUP = "cleanup() {"
IF_CLEANUP_PATHS_0_THEN = "if (( ${#CLEANUP_PATHS[@]} > 0 )); then"
READONLY_RUN_LOG_DIR_RUN_LOG_DIR_T = (
    "readonly RUN_LOG_DIR=\"${RUN_LOG_DIR:-${TMPDIR:-/tmp}}\""
)
READONLY_INTEGER_PATTERN_0_9 = "readonly INTEGER_PATTERN='^[0-9]+$'"
DECLARE_RUN_LOG = "declare RUN_LOG=''"
DECLARE_A_CLEANUP_PATHS = "declare -a CLEANUP_PATHS=()"
RUNTIME = "runtime"

KNOWN = {
    "6": {
        "log": (
            LOG,
            LOCAL_LEVEL_1_LEVEL_REQUIRED,
            LOCAL_MESSAGE_2_MESSAGE_REQUIRED,
            LOCAL_NOW_EPOCHREALTIME,
            LOCAL_FRACTION_NOW,
            LOCAL_STAMP,
            LOCAL_LINE,
            TZ_UTC_PRINTF_V_STAMP_Y_M_DT_H_M_S,
            LINE_STAMP_FRACTION_0_3_Z_LEVEL_ME,
            IF_N_RUN_LOG_THEN,
            PRINTF_S_N_LINE_RUN_LOG,
            FI,
            IF_LEVEL_INFO_THEN,
            PRINTF_S_S_N_SCRIPT_NAME_LINE_2,
            FI,
            CLOSE_BRACE,
        ),
        "die": (
            DIE,
            LOCAL_STATUS_1_STATUS_REQUIRED,
            LOCAL_MESSAGE_2_MESSAGE_REQUIRED,
            LOG_ERROR_MESSAGE,
            EXIT_STATUS,
            CLOSE_BRACE,
        ),
        "on_error": (
            ON_ERROR,
            LOCAL_STATUS,
            LOCAL_LINE_NO_1_LINE_REQUIRED,
            LOCAL_COMMAND_TEXT_2_COMMAND_REQUI,
            LOCAL_WHERE_FUNCNAME_1_MAIN,
            LOG_ERROR_FAILED_STATUS_STATUS_AT,
            CLOSE_BRACE,
        ),
        "require_commands": (
            REQUIRE_COMMANDS,
            LOCAL_CMD,
            FOR_CMD_IN_DO,
            COMMAND_V_CMD_DEV_NULL_DIE_1_MISSI,
            DONE,
            CLOSE_BRACE,
        ),
        "require_integer": (
            REQUIRE_INTEGER,
            LOCAL_NAME_1_NAME_REQUIRED,
            LOCAL_VALUE_2_VALUE_REQUIRED,
            IF_VALUE_INTEGER_PATTERN_THEN,
            DIE_2_NAME_MUST_BE_A_WHOLE_NUMBER,
            FI,
            CLOSE_BRACE,
        ),
        "start_run_log": (
            START_RUN_LOG,
            LOCAL_STAMP,
            LOCAL_CMD,
            FOR_CMD_IN_DATE_MKTEMP_DO,
            COMMAND_V_CMD_DEV_NULL_DIE_1_MISSI,
            DONE,
            STAMP_DATE_U_Y_M_DT_H_M_SZ,
            RUN_LOG_MKTEMP_RUN_LOG_DIR_SCRIPT,
            LOG_INFO_STARTED_SCRIPT_NAME,
            CLOSE_BRACE,
        ),
        "cleanup": (
            CLEANUP,
            LOCAL_STATUS,
            "log INFO \"finished with status ${status}\"",
            IF_CLEANUP_PATHS_0_THEN,
            "rm -rf -- \"${CLEANUP_PATHS[@]:?no paths to remove}\"",
            FI,
            CLOSE_BRACE,
        ),
        RUNTIME: (
            READONLY_RUN_LOG_DIR_RUN_LOG_DIR_T,
            READONLY_INTEGER_PATTERN_0_9,
            DECLARE_RUN_LOG,
            DECLARE_A_CLEANUP_PATHS,
            LOG,
            LOCAL_LEVEL_1_LEVEL_REQUIRED,
            LOCAL_MESSAGE_2_MESSAGE_REQUIRED,
            LOCAL_NOW_EPOCHREALTIME,
            LOCAL_FRACTION_NOW,
            LOCAL_STAMP,
            LOCAL_LINE,
            TZ_UTC_PRINTF_V_STAMP_Y_M_DT_H_M_S,
            LINE_STAMP_FRACTION_0_3_Z_LEVEL_ME,
            IF_N_RUN_LOG_THEN,
            PRINTF_S_N_LINE_RUN_LOG,
            FI,
            IF_LEVEL_INFO_THEN,
            PRINTF_S_S_N_SCRIPT_NAME_LINE_2,
            FI,
            CLOSE_BRACE,
            DIE,
            LOCAL_STATUS_1_STATUS_REQUIRED,
            LOCAL_MESSAGE_2_MESSAGE_REQUIRED,
            LOG_ERROR_MESSAGE,
            EXIT_STATUS,
            CLOSE_BRACE,
            ON_ERROR,
            LOCAL_STATUS,
            LOCAL_LINE_NO_1_LINE_REQUIRED,
            LOCAL_COMMAND_TEXT_2_COMMAND_REQUI,
            LOCAL_WHERE_FUNCNAME_1_MAIN,
            LOG_ERROR_FAILED_STATUS_STATUS_AT,
            CLOSE_BRACE,
            REQUIRE_COMMANDS,
            LOCAL_CMD,
            FOR_CMD_IN_DO,
            COMMAND_V_CMD_DEV_NULL_DIE_1_MISSI,
            DONE,
            CLOSE_BRACE,
            REQUIRE_INTEGER,
            LOCAL_NAME_1_NAME_REQUIRED,
            LOCAL_VALUE_2_VALUE_REQUIRED,
            IF_VALUE_INTEGER_PATTERN_THEN,
            DIE_2_NAME_MUST_BE_A_WHOLE_NUMBER,
            FI,
            CLOSE_BRACE,
            START_RUN_LOG,
            LOCAL_STAMP,
            LOCAL_CMD,
            FOR_CMD_IN_DATE_MKTEMP_DO,
            COMMAND_V_CMD_DEV_NULL_DIE_1_MISSI,
            DONE,
            STAMP_DATE_U_Y_M_DT_H_M_SZ,
            RUN_LOG_MKTEMP_RUN_LOG_DIR_SCRIPT,
            LOG_INFO_STARTED_SCRIPT_NAME,
            CLOSE_BRACE,
            CLEANUP,
            LOCAL_STATUS,
            "log INFO \"finished with status ${status}\"",
            IF_CLEANUP_PATHS_0_THEN,
            "rm -rf -- \"${CLEANUP_PATHS[@]:?no paths to remove}\"",
            FI,
            CLOSE_BRACE,
        ),
    },
    "7.draft-4": {
        RUNTIME: (
            READONLY_RUN_LOG_DIR_RUN_LOG_DIR_T,
            READONLY_INTEGER_PATTERN_0_9,
            DECLARE_RUN_LOG,
            DECLARE_A_CLEANUP_PATHS,
            LOG,
            LOCAL_LEVEL_1_LEVEL_REQUIRED,
            LOCAL_MESSAGE_2_MESSAGE_REQUIRED,
            LOCAL_NOW_EPOCHREALTIME,
            LOCAL_FRACTION_NOW,
            LOCAL_STAMP,
            LOCAL_LINE,
            TZ_UTC_PRINTF_V_STAMP_Y_M_DT_H_M_S,
            LINE_STAMP_FRACTION_0_3_Z_LEVEL_ME,
            IF_N_RUN_LOG_THEN,
            PRINTF_S_N_LINE_RUN_LOG,
            FI,
            IF_LEVEL_INFO_THEN,
            PRINTF_S_S_N_SCRIPT_NAME_LINE_2,
            FI,
            CLOSE_BRACE,
            DIE,
            LOCAL_STATUS_1_STATUS_REQUIRED,
            LOCAL_MESSAGE_2_MESSAGE_REQUIRED,
            LOG_ERROR_MESSAGE,
            EXIT_STATUS,
            CLOSE_BRACE,
            ON_ERROR,
            LOCAL_STATUS,
            LOCAL_LINE_NO_1_LINE_REQUIRED,
            LOCAL_COMMAND_TEXT_2_COMMAND_REQUI,
            LOCAL_WHERE_FUNCNAME_1_MAIN,
            LOG_ERROR_FAILED_STATUS_STATUS_AT,
            CLOSE_BRACE,
            REQUIRE_COMMANDS,
            LOCAL_CMD,
            FOR_CMD_IN_DO,
            COMMAND_V_CMD_DEV_NULL_DIE_1_MISSI,
            DONE,
            CLOSE_BRACE,
            REQUIRE_INTEGER,
            LOCAL_NAME_1_NAME_REQUIRED,
            LOCAL_VALUE_2_VALUE_REQUIRED,
            IF_VALUE_INTEGER_PATTERN_THEN,
            DIE_2_NAME_MUST_BE_A_WHOLE_NUMBER,
            FI,
            CLOSE_BRACE,
            START_RUN_LOG,
            LOCAL_STAMP,
            LOCAL_CMD,
            FOR_CMD_IN_DATE_MKTEMP_DO,
            COMMAND_V_CMD_DEV_NULL_DIE_1_MISSI,
            DONE,
            STAMP_DATE_U_Y_M_DT_H_M_SZ,
            RUN_LOG_MKTEMP_RUN_LOG_DIR_SCRIPT,
            LOG_INFO_STARTED_SCRIPT_NAME,
            CLOSE_BRACE,
            "end_run_log() {",
            LOCAL_STATUS_1_STATUS_REQUIRED,
            IF_CLEANUP_PATHS_0_THEN,
            "if ! rm -rf -- \"${CLEANUP_PATHS[@]:?no paths to remove}\"; then",
            "log WARN 'some temporary paths could not be removed'",
            FI,
            FI,
            IF_N_RUN_LOG_THEN,
            "log INFO \"finished with status ${status} after ${SECONDS} "
            "seconds\"",
            "printf 'log: %s\\n' \"${RUN_LOG}\" >&2",
            FI,
            CLOSE_BRACE,
            CLEANUP,
            LOCAL_STATUS,
            "end_run_log \"${status}\"",
            CLOSE_BRACE,
        ),
    },
    "7.draft-5": {
        RUNTIME: (
            READONLY_RUN_LOG_DIR_RUN_LOG_DIR_T,
            READONLY_INTEGER_PATTERN_0_9,
            DECLARE_RUN_LOG,
            DECLARE_A_CLEANUP_PATHS,
            LOG,
            LOCAL_LEVEL_1_LEVEL_REQUIRED,
            LOCAL_MESSAGE_2_MESSAGE_REQUIRED,
            LOCAL_NOW_EPOCHREALTIME,
            LOCAL_FRACTION_NOW,
            LOCAL_STAMP,
            LOCAL_LINE,
            TZ_UTC_PRINTF_V_STAMP_Y_M_DT_H_M_S,
            LINE_STAMP_FRACTION_0_3_Z_LEVEL_ME,
            IF_N_RUN_LOG_THEN,
            PRINTF_S_N_LINE_RUN_LOG,
            FI,
            IF_LEVEL_INFO_THEN,
            PRINTF_S_S_N_SCRIPT_NAME_LINE_2,
            FI,
            CLOSE_BRACE,
            DIE,
            LOCAL_STATUS_1_STATUS_REQUIRED,
            LOCAL_MESSAGE_2_MESSAGE_REQUIRED,
            LOG_ERROR_MESSAGE,
            EXIT_STATUS,
            CLOSE_BRACE,
            ON_ERROR,
            LOCAL_STATUS,
            LOCAL_LINE_NO_1_LINE_REQUIRED,
            LOCAL_COMMAND_TEXT_2_COMMAND_REQUI,
            LOCAL_WHERE_FUNCNAME_1_MAIN,
            LOG_ERROR_FAILED_STATUS_STATUS_AT,
            CLOSE_BRACE,
            REQUIRE_COMMANDS,
            LOCAL_CMD,
            FOR_CMD_IN_DO,
            COMMAND_V_CMD_DEV_NULL_DIE_1_MISSI,
            DONE,
            CLOSE_BRACE,
            REQUIRE_INTEGER,
            LOCAL_NAME_1_NAME_REQUIRED,
            LOCAL_VALUE_2_VALUE_REQUIRED,
            IF_VALUE_INTEGER_PATTERN_THEN,
            DIE_2_NAME_MUST_BE_A_WHOLE_NUMBER,
            FI,
            CLOSE_BRACE,
            START_RUN_LOG,
            LOCAL_STAMP,
            LOCAL_CMD,
            "local final",
            "local user",
            "local arg",
            "local names=''",
            "local others=0",
            "for cmd in date id mktemp mv; do",
            COMMAND_V_CMD_DEV_NULL_DIE_1_MISSI,
            DONE,
            STAMP_DATE_U_Y_M_DT_H_M_SZ,
            "RUN_LOG=\"$(mktemp "
            "\"${RUN_LOG_DIR}/${SCRIPT_NAME}-${stamp}-$$.XXXXXX\")\"",
            "final=\"${RUN_LOG%.*}.log\"",
            "mv -- \"${RUN_LOG}\" \"${final}\"",
            "RUN_LOG=\"${final}\"",
            "user=\"$(id -un 2> /dev/null || id -u)\"",
            "log INFO \"started ${SCRIPT_NAME} (process $$)\"",
            "log INFO \"user ${user} on host ${HOSTNAME}\"",
            "log INFO \"directory ${PWD}, script ${0}\"",
            "for arg in \"$@\"; do",
            "if [[ \"${arg}\" == --* ]]; then",
            "names+=\" ${arg%%=*}\"",
            "elif [[ \"${arg}\" == -?* ]]; then",
            "names+=\" ${arg:0:2}\"",
            "else",
            "others=$(( others + 1 ))",
            FI,
            DONE,
            "log INFO \"options${names:- none} (${others} other arguments)\"",
            CLOSE_BRACE,
            "end_run_log() {",
            LOCAL_STATUS_1_STATUS_REQUIRED,
            IF_CLEANUP_PATHS_0_THEN,
            "if ! rm -rf -- \"${CLEANUP_PATHS[@]:?no paths to remove}\"; then",
            "log WARN 'some temporary paths could not be removed'",
            FI,
            FI,
            IF_N_RUN_LOG_THEN,
            "log INFO \"finished with status ${status} after ${SECONDS} "
            "seconds\"",
            "printf 'log: %s\\n' \"${RUN_LOG}\" >&2",
            FI,
            CLOSE_BRACE,
            CLEANUP,
            LOCAL_STATUS,
            "end_run_log \"${status}\"",
            CLOSE_BRACE,
        ),
    },
}
