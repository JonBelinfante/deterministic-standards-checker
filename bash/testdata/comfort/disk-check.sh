#!/usr/bin/env bash
# script-kind: executable
# Purpose: Fail when the filesystem holding a path is fuller than a limit.
# Usage: disk-check.sh [-h | --help] [--max-percent PERCENT]
# Requires: awk cat df
# Exit codes: 0 success, 1 failure, 2 usage or configuration error
set -Eeuo pipefail

if (( BASH_VERSINFO[0] * 100 + BASH_VERSINFO[1] < 500 )); then
  printf '%s requires Bash 5.0 or later\n' "${0##*/}" >&2
  exit 1
fi

shopt -s inherit_errexit
export LC_COLLATE=C

# Environment: CHECK_PATH is required (checked in check_environment).
# MAX_PERCENT defaults to 90. RUN_LOG_DIR defaults to the temporary directory.
readonly CHECK_PATH="${CHECK_PATH:-}"
readonly MAX_PERCENT="${MAX_PERCENT:-90}"

readonly SCRIPT_NAME="${0##*/}"
readonly SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"

source "${SCRIPT_DIR}runtime.sh"

# Print how to run this script.
usage() {
  cat <<'USAGE'
Usage: disk-check.sh [-h | --help] [--max-percent PERCENT]

Fail when the filesystem holding CHECK_PATH is fuller than PERCENT.

Environment:
  CHECK_PATH   path to check (required)
  MAX_PERCENT  default for --max-percent (default 90)
  RUN_LOG_DIR  directory for this run's log file (default: temporary directory)

Exit codes: 0 success, 1 over the limit or failure, 2 usage or configuration error
USAGE
}

# Fail early if a required environment value is missing.
check_environment() {
  if [[ -z "${CHECK_PATH}" ]]; then
    die 2 'CHECK_PATH must be set'
  fi
}

# Print the percentage of space used on the filesystem holding a path, without the percent sign.
used_percent() {
  local path="${1:?path required}"

  df -P "${path}" | awk 'NR == 2 { sub(/%/, "", $5); print $5 }'
}

# Fail if the filesystem holding a path is fuller than the limit.
check_usage() {
  local path="${1:?path required}"
  local max_percent="${2:?limit required}"
  local used

  used="$(used_percent "${path}")"
  if (( used > max_percent )); then
    die 1 "${path} is ${used} percent full, limit is ${max_percent}"
  fi
  printf '%s is %s percent full.\n' "${path}" "${used}"
}

# Script entry point.
main() {
  local max_percent="${MAX_PERCENT}"

  start_run_log "$@"

  while (( $# > 0 )); do
    case "${1}" in
      -h | --help)
        usage
        return 0
        ;;
      --max-percent)
        (( $# >= 2 )) || die 2 '--max-percent needs a value'
        max_percent="${2}"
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

  (( $# == 0 )) || die 2 "unexpected argument: ${1} (try --help)"
  check_environment
  require_integer '--max-percent' "${max_percent}"

  check_usage "${CHECK_PATH}" "${max_percent}"
}

trap 'on_error "${LINENO}" "${BASH_COMMAND}"' ERR
trap cleanup EXIT

trap_signals

main "$@"
