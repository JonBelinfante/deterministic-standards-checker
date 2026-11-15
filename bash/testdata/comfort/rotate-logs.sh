#!/usr/bin/env bash
# script-kind: executable
# Purpose: Compress old logs and report the largest remaining ones.
# Usage: rotate-logs.sh [-h | --help] [--keep-days DAYS]
# Requires: awk cat du find gzip mktemp mv sort
# Exit codes: 0 success, 1 failure, 2 usage or configuration error
set -Eeuo pipefail

if (( BASH_VERSINFO[0] * 100 + BASH_VERSINFO[1] < 500 )); then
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
readonly KEEP_DAYS="${KEEP_DAYS:-14}"

readonly SCRIPT_NAME="${0##*/}"
readonly SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"

source "${SCRIPT_DIR}runtime.sh"

# Print how to run this script.
usage() {
  cat <<'USAGE'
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

# Fail early if a required environment value is missing.
check_environment() {
  if [[ -z "${LOG_DIR}" ]]; then
    die 2 'LOG_DIR must be set'
  fi
  if [[ -z "${REPORT_FILE}" ]]; then
    die 2 'REPORT_FILE must be set'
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

  if (( ${#old_logs[@]} == 0 )); then
    printf 'Nothing to compress.\n'
  elif (( ${#old_logs[@]} == 1 )); then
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

  start_run_log "$@"

  while (( $# > 0 )); do
    case "${1}" in
      -h | --help)
        usage
        return 0
        ;;
      --keep-days)
        (( $# >= 2 )) || die 2 '--keep-days needs a value'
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

  (( $# == 0 )) || die 2 "unexpected argument: ${1} (try --help)"
  check_environment
  require_commands awk cat du find gzip mktemp mv sort
  require_integer '--keep-days' "${keep_days}"

  compress_old "${LOG_DIR}" "${keep_days}"
  write_report "${LOG_DIR}" "${REPORT_FILE}"
}

trap 'on_error "${LINENO}" "${BASH_COMMAND}"' ERR
trap cleanup EXIT

trap_signals

main "$@"
