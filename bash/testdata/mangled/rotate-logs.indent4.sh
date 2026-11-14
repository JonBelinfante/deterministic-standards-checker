#!/usr/bin/env bash
# script-kind: executable
# Purpose: Compress old logs and report the largest remaining ones.
# Usage: rotate-logs.sh [-h | --help] [--keep-days DAYS]
# Requires: awk cat date du find gzip mktemp mv rm sort
# Exit codes: 0 success, 1 failure, 2 usage or configuration error
set -Eeuo pipefail

if ((BASH_VERSINFO[0] * 100 + BASH_VERSINFO[1] < 404)); then
    printf '%s requires Bash 5.0 or later\n' "${0##*/}" >&2
    exit 1
fi

shopt -s inherit_errexit
export LC_COLLATE=C

# Environment: LOG_DIR and REPORT_FILE are required (checked in check_environment).
# RUN_LOG_DIR defaults to the temporary directory. KEEP_DAYS defaults to 14.
# CONFIG_FILE may name a file that supplies defaults for any of them.
readonly CONFIG_FILE="${CONFIG_FILE:-}"
[[ -z "${CONFIG_FILE}" ]] || source "${CONFIG_FILE}"
readonly LOG_DIR="${LOG_DIR:-}"
readonly REPORT_FILE="${REPORT_FILE:-}"
readonly RUN_LOG_DIR="${RUN_LOG_DIR:-${TMPDIR:-/tmp}}"
readonly KEEP_DAYS="${KEEP_DAYS:-14}"

readonly SCRIPT_NAME="${0##*/}"
readonly INTEGER_PATTERN='^[0-9]+$'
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
Usage: rotate-logs.sh [-h | --help] [--keep-days DAYS]

Compress logs older than DAYS and write a report of the largest remaining.

Environment:
  LOG_DIR      directory containing .log files (required)
  REPORT_FILE  path of the report to write (required)
  RUN_LOG_DIR  directory for this run's log file (default: temporary directory)
  KEEP_DAYS    default for --keep-days (default 14)
  CONFIG_FILE  file that supplies defaults for the values above (optional)

Exit codes: 0 success, 1 failure, 2 usage or configuration error
USAGE
}

# Fail early if a required command is missing.
require_commands() {
    local cmd

    for cmd in "$@"; do
        command -v "${cmd}" > /dev/null || die 1 "missing required command: ${cmd}"
    done
}

# Fail early if a required environment value is missing.
check_environment() {
    if [[ -z "${LOG_DIR}" ]]; then
        die 2 'LOG_DIR must be set'
    fi
    if [[ -z "${REPORT_FILE}" ]]; then
        die 2 'REPORT_FILE must be set'
    fi
}

# Fail early if a value is not a whole number.
require_integer() {
    local name="${1:?name required}"
    local value="${2:?value required}"

    if [[ ! "${value}" =~ ${INTEGER_PATTERN} ]]; then
        die 2 "${name} must be a whole number, got: ${value}"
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

# Compress each log file in a directory that is older than the given number of days.
compress_old() {
    local dir="${1:?directory required}"
    local keep_days="${2:?days required}"
    local -a old_logs=()
    local output
    local old_log

    log INFO "compressing logs older than ${keep_days} days in ${dir}"
    output="$(find "${dir}" -name '*.log' -mtime "+${keep_days}")"
    if [[ -n "${output}" ]]; then
        mapfile -t old_logs <<< "${output}"
    fi

    if ((${#old_logs[@]} == 0)); then
        printf 'Nothing to compress.\n'
    elif ((${#old_logs[@]} == 1)); then
        printf 'Compressing 1 log.\n'
    else
        printf 'Compressing %d logs.\n' "${#old_logs[@]}"
    fi

    for old_log in "${old_logs[@]}"; do
        gzip -- "${old_log}"
    done
}

# Print the three largest uncompressed logs in a directory, largest first.
# Uses awk rather than head so a closed pipe cannot trip pipefail.
largest_logs() {
    local dir="${1:?directory required}"

    (
        cd "${dir}"
        find . -name '*.log' -exec du -k {} + |
            sort -rn |
            awk 'NR <= 3 { print }'
    )
}

# Write a report of the largest logs to a file, replacing it only when complete.
write_report() {
    local dir="${1:?directory required}"
    local report="${2:?report path required}"
    local work_file
    local output
    local line

    log INFO "writing report ${report}"
    work_file="$(mktemp "${report}.XXXXXX")"
    CLEANUP_PATHS+=("${work_file}")

    output="$(largest_logs "${dir}")"
    if [[ -n "${output}" ]]; then
        while IFS= read -r line; do
            printf 'Large log: %s\n' "${line}" >> "${work_file}"
        done <<< "${output}"
    fi

    mv -- "${work_file}" "${report}"
}

# Script entry point.
main() {
    local keep_days="${KEEP_DAYS}"

    require_commands awk cat date du find gzip mktemp mv rm sort
    start_run_log

    while (($# > 0)); do
        case "${1}" in
            -h | --help)
                usage
                return 0
                ;;
            --keep-days)
                (($# >= 2)) || die 2 '--keep-days needs a value'
                keep_days="${2}"
                shift 2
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
    require_integer '--keep-days' "${keep_days}"

    compress_old "${LOG_DIR}" "${keep_days}"
    write_report "${LOG_DIR}" "${REPORT_FILE}"
}

trap 'on_error "${LINENO}" "${BASH_COMMAND}"' ERR
trap cleanup EXIT

main "$@"
