#!/usr/bin/env bash
# script-kind: executable
# Purpose: Print the line count of each text file in a directory.
# Usage: count-lines.sh [-h | --help]
# Requires: cat date find mktemp rm wc
# Exit codes: 0 success, 1 failure, 2 usage or configuration error
set -Eeuo pipefail

if ((BASH_VERSINFO[0] * 100 + BASH_VERSINFO[1] < 404)); then
    printf '%s requires Bash 5.0 or later\n' "${0##*/}" >&2
    exit 1
fi

shopt -s inherit_errexit

# Environment: TARGET_DIR is required (checked in check_environment).
# RUN_LOG_DIR defaults to the temporary directory.
readonly TARGET_DIR="${TARGET_DIR:-}"
readonly RUN_LOG_DIR="${RUN_LOG_DIR:-${TMPDIR:-/tmp}}"

readonly SCRIPT_NAME="${0##*/}"
declare RUN_LOG=''
declare -a CLEANUP_PATHS=()

# Append a line to the run log and, for WARN and ERROR, to standard error.
log() {
    local level="${1:?level required}"
    local message="${2:?message required}"
    local now="${EPOCHREALTIME}"
    local fraction="${now#*[.,]}"
    local stamp
    local line

    TZ=UTC printf -v stamp '%(%Y-%m-%dT%H:%M:%S)T' "${now%%[.,]*}"
    line="${stamp}.${fraction:0:3}Z ${level} ${message}"
    if [[ -n "${RUN_LOG}" ]]; then
        printf '%s\n' "${line}" >> "${RUN_LOG}"
    fi
    if [[ "${level}" != 'INFO' ]]; then
        printf '%s: %s\n' "${SCRIPT_NAME}" "${line}" >&2
    fi
}

# Log an error, then exit with the given status.
die() {
    local status="${1:?status required}"
    local message="${2:?message required}"

    log ERROR "${message}"
    exit "${status}"
}

# Log where a command failed: its line, the function it was in, and the command itself.
on_error() {
    local status="${?}"
    local line_no="${1:?line required}"
    local command_text="${2:?command required}"
    local where="${FUNCNAME[1]:-main}"

    log ERROR "failed (status ${status}) at line ${line_no} in ${where}: ${command_text}"
}

# Print how to run this script.
usage() {
    cat << 'USAGE'
Usage: count-lines.sh [-h | --help]

Print the line count of each .txt file in TARGET_DIR.

Environment:
  TARGET_DIR   directory to look in (required)
  RUN_LOG_DIR  directory for this run's log file (default: temporary directory)

Exit codes: 0 success, 1 failure, 2 usage or configuration error
USAGE
}

# Fail early if a required environment value is missing.
check_environment() {
    if [[ -z "${TARGET_DIR}" ]]; then
        die 2 'TARGET_DIR must be set'
    fi
}

# Create this run's log file in RUN_LOG_DIR and record the start.
start_run_log() {
    local stamp

    stamp="$(date -u +%Y%m%dT%H%M%SZ)"
    RUN_LOG="$(mktemp "${RUN_LOG_DIR}/${SCRIPT_NAME}-${stamp}.XXXXXX")"
    log INFO "started ${SCRIPT_NAME}"
}

# Record how the run ended, then remove temporary files created by this script.
cleanup() {
    local status="${?}"

    log INFO "finished with status ${status}"
    if ((${#CLEANUP_PATHS[@]} > 0)); then
        rm -rf -- "${CLEANUP_PATHS[@]:?no paths to remove}"
    fi
}

# Print the line count of each .txt file in a directory.
count_lines() {
    local dir="${1:?directory required}"

    find "${dir}" -name '*.txt' -exec wc -l {} +
}

# Script entry point.
main() {
    start_run_log

    while (($# > 0)); do
        case "${1}" in
            -h | --help)
                usage
                return 0
                ;;
            --)
                shift
                break
                ;;
            -*)
                die 2 "unknown option: ${1} (try --help)"
                ;;
            *)
                die 2 "unexpected argument: ${1} (try --help)"
                ;;
        esac
    done

    (($# == 0)) || die 2 "unexpected argument: ${1} (try --help)"
    check_environment

    count_lines "${TARGET_DIR}"
}

trap 'on_error "${LINENO}" "${BASH_COMMAND}"' ERR
trap cleanup EXIT

main "$@"
