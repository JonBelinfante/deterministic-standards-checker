#!/usr/bin/env bash
# script-kind: executable
# Purpose: Print a greeting.
# Usage: hello.sh [-h | --help] [NAME]
# Requires: cat
# Exit codes: 0 success, 1 failure, 2 usage or configuration error
set -Eeuo pipefail

if ((BASH_VERSINFO[0] * 100 + BASH_VERSINFO[1] < 404)); then
    printf '%s requires Bash 5.0 or later\n' "${0##*/}" >&2
    exit 1
fi

shopt -s inherit_errexit

# Environment: RUN_LOG_DIR defaults to the temporary directory.
readonly RUN_LOG_DIR="${RUN_LOG_DIR:-${TMPDIR:-/tmp}}"

readonly SCRIPT_NAME="${0##*/}"
readonly RUN_LOG="${RUN_LOG_DIR}/${SCRIPT_NAME}.log"

# Append a line to the log and, for WARN and ERROR, to standard error.
log() {
    local level="${1:?level required}"
    local message="${2:?message required}"
    local now="${EPOCHREALTIME}"
    local fraction="${now#*[.,]}"
    local stamp
    local line

    TZ=UTC printf -v stamp '%(%Y-%m-%dT%H:%M:%S)T' "${now%%[.,]*}"
    line="${stamp}.${fraction:0:3}Z ${level} ${message}"
    printf '%s\n' "${line}" >> "${RUN_LOG}"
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

# Print how to run this script.
usage() {
    cat << 'USAGE'
Usage: hello.sh [-h | --help] [NAME]

Print a greeting. NAME defaults to world.

Environment:
  RUN_LOG_DIR  directory for the log file (default: temporary directory)

Exit codes: 0 success, 1 failure, 2 usage or configuration error
USAGE
}

# Print a greeting for a name.
greet() {
    local name="${1:?name required}"

    log INFO "greeting ${name}"
    printf 'Hello, %s.\n' "${name}"
}

# Script entry point.
main() {
    case "${1:-}" in
        -h | --help)
            usage
            ;;
        -*)
            die 2 "unknown option: ${1} (try --help)"
            ;;
        *)
            greet "${1:-world}"
            ;;
    esac
}

main "$@"
