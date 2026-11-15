#!/usr/bin/env bash
# script-kind: executable
# Purpose: Print the line count of each text file in a directory.
# Usage: count-lines.sh [-h | --help]
# Requires: cat find wc
# Exit codes: 0 success, 1 failure, 2 usage or configuration error
set -Eeuo pipefail

if (( BASH_VERSINFO[0] * 100 + BASH_VERSINFO[1] < 500 )); then
  printf '%s requires Bash 5.0 or later\n' "${0##*/}" >&2
  exit 1
fi

shopt -s inherit_errexit

# Environment: TARGET_DIR is required (checked in check_environment).
# RUN_LOG_DIR defaults to the temporary directory.
readonly TARGET_DIR="${TARGET_DIR:-}"

readonly SCRIPT_NAME="${0##*/}"
readonly SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"

source "${SCRIPT_DIR}runtime.sh"

# Print how to run this script.
usage() {
  cat <<'USAGE'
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

# Print the line count of each .txt file in a directory.
count_lines() {
  local dir="${1:?directory required}"

  find "${dir}" -name '*.txt' -exec wc -l {} +
}

# Script entry point.
main() {
  start_run_log "$@"

  while (( $# > 0 )); do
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

  (( $# == 0 )) || die 2 "unexpected argument: ${1} (try --help)"
  check_environment

  count_lines "${TARGET_DIR}"
}

trap 'on_error "${LINENO}" "${BASH_COMMAND}"' ERR
trap cleanup EXIT

trap_signals

main "$@"
