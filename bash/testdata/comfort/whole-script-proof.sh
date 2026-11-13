#!/usr/bin/env bash
# script-kind: executable
# Purpose: Summarise the text files in a directory: lines by file type and the largest files.
# Usage: whole-script-proof.sh [-h | --help] [--top COUNT]
# Requires: awk cat date find mktemp mv rm sort wc
# Exit codes: 0 success, 1 failure, 2 usage or configuration error
set -Eeuo pipefail

if (( BASH_VERSINFO[0] * 100 + BASH_VERSINFO[1] < 500 )); then
  printf '%s requires Bash 5.0 or later\n' "${0##*/}" >&2
  exit 1
fi

shopt -s inherit_errexit
export LC_COLLATE=C

# Environment: SCAN_DIR and REPORT_FILE are required (checked in check_environment).
# RUN_LOG_DIR defaults to the temporary directory. TOP_COUNT defaults to 3.
# CONFIG_FILE may name a file that supplies defaults for any of them.
readonly CONFIG_FILE="${CONFIG_FILE:-}"
[[ -z "${CONFIG_FILE}" ]] || source "${CONFIG_FILE}"
readonly SCAN_DIR="${SCAN_DIR:-}"
readonly REPORT_FILE="${REPORT_FILE:-}"
readonly RUN_LOG_DIR="${RUN_LOG_DIR:-${TMPDIR:-/tmp}}"
readonly TOP_COUNT="${TOP_COUNT:-3}"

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
  cat <<'USAGE'
Usage: whole-script-proof.sh [-h | --help] [--top COUNT]

Count the lines in the files of a directory tree that have a file extension,
total them by extension, and write a report that also lists the largest files.

Environment:
  SCAN_DIR     directory to scan (required)
  REPORT_FILE  path of the report to write (required)
  RUN_LOG_DIR  directory for this run's log file (default: temporary directory)
  TOP_COUNT    default for --top (default 3)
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

# Fail early if a value is not a whole number.
require_integer() {
  local name="${1:?name required}"
  local value="${2:?value required}"

  if [[ ! "${value}" =~ ${INTEGER_PATTERN} ]]; then
    die 2 "${name} must be a whole number, got: ${value}"
  fi
}

# Fail early if a required environment value is missing or wrong.
check_environment() {
  if [[ -z "${SCAN_DIR}" ]]; then
    die 2 'SCAN_DIR must be set'
  fi
  if [[ -z "${REPORT_FILE}" ]]; then
    die 2 'REPORT_FILE must be set'
  fi
  require_integer TOP_COUNT "${TOP_COUNT}"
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
  if (( ${#CLEANUP_PATHS[@]} > 0 )); then
    rm -f -- "${CLEANUP_PATHS[@]}"
  fi
}

# Fail early if the directory to scan is missing.
check_directory() {
  local dir="${1:?directory required}"

  log INFO "checking ${dir}"
  if [[ ! -d "${dir}" ]]; then
    die 2 "not a directory: ${dir}"
  fi
}

# Print the extension of a file name, or none when it has no extension.
extension_of() {
  local path="${1:?path required}"
  local name="${path##*/}"

  if [[ "${name}" == *.* ]]; then
    printf '%s\n' "${name##*.}"
  else
    printf '%s\n' 'none'
  fi
}

# Print the number of lines in a file.
count_lines() {
  local path="${1:?path required}"
  local total

  total="$(wc -l < "${path}")"
  printf '%d\n' "$(( total ))"
}

# Write one line for each file with an extension: its line count, a space and its path.
scan_tree() {
  local dir="${1:?directory required}"
  local listing="${2:?listing path required}"
  local output
  local -a paths=()
  local path
  local lines

  log INFO "scanning ${dir}"
  output="$(find "${dir}" -type f -name '*.*')"
  if [[ -n "${output}" ]]; then
    mapfile -t paths <<< "${output}"
  fi

  for path in "${paths[@]}"; do
    lines="$(count_lines "${path}")"
    printf '%s %s\n' "${lines}" "${path}" >> "${listing}"
  done
}

# Print the total lines for each file extension in a listing, in name order.
summarise_types() {
  local listing="${1:?listing path required}"
  local -A totals=()
  local -a rows=()
  local entry
  local lines
  local path
  local type_name
  local current

  log INFO 'summarising lines by file type'
  while IFS= read -r entry; do
    lines="${entry%% *}"
    path="${entry#* }"
    type_name="$(extension_of "${path}")"
    current="${totals[${type_name}]:-0}"
    totals[${type_name}]=$(( current + lines ))
  done < "${listing}"

  for type_name in "${!totals[@]}"; do
    rows+=("${type_name} ${totals[${type_name}]}")
  done
  if (( ${#rows[@]} > 0 )); then
    printf '%s\n' "${rows[@]}" | sort
  fi
}

# Print the largest files in a listing, largest first.
largest_files() {
  local listing="${1:?listing path required}"
  local top="${2:?top count required}"

  log INFO "listing the ${top} largest files"
  sort -rn "${listing}" | awk -v top="${top}" 'NR <= top { print }'
}

# Write the report to a file, replacing it only when it is complete.
write_report() {
  local dir="${1:?directory required}"
  local report="${2:?report path required}"
  local top="${3:?top count required}"
  local listing
  local work_file

  log INFO 'writing the report'
  listing="$(mktemp "${RUN_LOG_DIR}/${SCRIPT_NAME}-listing.XXXXXX")"
  CLEANUP_PATHS+=("${listing}")
  work_file="$(mktemp "${report}.XXXXXX")"
  CLEANUP_PATHS+=("${work_file}")

  scan_tree "${dir}" "${listing}"
  {
    printf 'Lines by file type:\n'
    summarise_types "${listing}"
    printf 'Largest files:\n'
    largest_files "${listing}" "${top}"
  } > "${work_file}"
  mv -- "${work_file}" "${report}"
}

# Show the finished report on standard output.
show_report() {
  local report="${1:?report path required}"

  log INFO 'showing the report'
  cat -- "${report}"
}

# Script entry point.
main() {
  local top_count="${TOP_COUNT}"

  require_commands awk cat date find mktemp mv rm sort wc
  start_run_log

  while (( $# > 0 )); do
    case "${1}" in
      -h | --help)
        usage
        return 0
        ;;
      --top)
        (( $# >= 2 )) || die 2 '--top needs a value'
        top_count="${2}"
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
  require_integer '--top' "${top_count}"

  check_directory "${SCAN_DIR}"
  write_report "${SCAN_DIR}" "${REPORT_FILE}" "${top_count}"
  show_report "${REPORT_FILE}"
}

trap 'on_error "${LINENO}" "${BASH_COMMAND}"' ERR
trap cleanup EXIT

main "$@"
