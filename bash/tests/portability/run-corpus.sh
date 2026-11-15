#!/usr/bin/env bash
# script-kind: executable
# Purpose: Run the comfort corpus and check its exit codes and key output, on any platform.
# Usage: run-corpus.sh [-h | --help]
# Requires: cat date find mkdir mktemp rm touch tr wc
# Exit codes: 0 all checks passed, 1 a check failed, 2 usage or configuration error
set -Eeuo pipefail

if (( BASH_VERSINFO[0] * 100 + BASH_VERSINFO[1] < 500 )); then
  printf '%s requires Bash 5.0 or later\n' "${0##*/}" >&2
  exit 1
fi

shopt -s inherit_errexit

# Environment: PATH, WORK_DIR (an empty directory the run may fill and delete) and CORPUS_DIR (the
# comfort corpus) are required, and are checked in check_environment. PATH is imported so that a
# clean environment can keep it. RUN_LOG_DIR defaults to the temporary directory and must exist.
readonly PATH="${PATH:-}"
readonly WORK_DIR="${WORK_DIR:-}"
readonly CORPUS_DIR="${CORPUS_DIR:-}"
readonly RUN_LOG_DIR="${RUN_LOG_DIR:-${TMPDIR:-/tmp}}"

readonly SCRIPT_NAME="${0##*/}"
readonly RESULTS_FILE="${WORK_DIR}/results.txt"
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

# Fail early if a required command is missing.
require_commands() {
  local cmd

  for cmd in "$@"; do
    command -v "${cmd}" > /dev/null || die 1 "missing required command: ${cmd}"
  done
}

# Print how to run this script.
usage() {
  cat <<'USAGE'
Usage: run-corpus.sh [-h | --help]

Portability test for the comfort corpus: run it on each platform, with that platform's
own tools on PATH. It runs every corpus script and checks exit codes and key output.
It needs Bash 5.0 or later on PATH as `bash`.

Environment:
  WORK_DIR     an empty directory to work in (required; deleted and recreated)
  CORPUS_DIR   the comfort corpus, testdata/comfort (required)
  RUN_LOG_DIR  directory for this run's log file, which must exist (default: tmp)

Exit codes: 0 all checks passed, 1 a check failed, 2 usage or configuration error
USAGE
}

# Fail early if a required environment value is missing.
check_environment() {
  if [[ -z "${PATH}" ]]; then
    die 2 'PATH must be set'
  fi
  if [[ -z "${WORK_DIR}" ]]; then
    die 2 'WORK_DIR must be set'
  fi
  if [[ -z "${CORPUS_DIR}" ]]; then
    die 2 'CORPUS_DIR must be set'
  fi
}

# Create this run's log file in RUN_LOG_DIR and record the start.
start_run_log() {
  local stamp
  local cmd

  for cmd in date mktemp; do
    command -v "${cmd}" > /dev/null || die 1 "missing required command: ${cmd}"
  done
  stamp="$(date -u +%Y%m%dT%H%M%SZ)"
  RUN_LOG="$(mktemp "${RUN_LOG_DIR}/${SCRIPT_NAME}-${stamp}.XXXXXX")"
  log INFO "started ${SCRIPT_NAME}"
}

# Remove the temporary paths of the run, write the last log line, and say where the log is.
end_run_log() {
  local status="${1:?status required}"

  if (( ${#CLEANUP_PATHS[@]} > 0 )); then
    if ! rm -rf -- "${CLEANUP_PATHS[@]:?no paths to remove}"; then
      log WARN 'some temporary paths could not be removed'
    fi
  fi
  if [[ -n "${RUN_LOG}" ]]; then
    log INFO "finished with status ${status} after ${SECONDS} seconds"
    printf 'log: %s\n' "${RUN_LOG}" >&2
  fi
}

# Record how the run ended: the EXIT handler.
cleanup() {
  local status="${?}"

  end_run_log "${status}"
}

# Record and show one result. WANT is EXIT:TEXT, the exit code and the text the output must hold.
# Usage: check_result LABEL WANT GOT_EXIT GOT_OUTPUT
check_result() {
  local label="${1:?label required}"
  local want="${2:?want required}"
  local got_exit="${3:?exit required}"
  local got_out="${4-}"
  local want_exit="${want%%:*}"
  local want_text="${want#*:}"

  if [[ "${got_exit}" == "${want_exit}" && "${got_out}" == *"${want_text}"* ]]; then
    printf 'PASS\n' >> "${RESULTS_FILE}"
    printf 'PASS  %-58s exit=%s\n' "${label}" "${got_exit}"
  else
    printf 'FAIL\n' >> "${RESULTS_FILE}"
    printf 'FAIL  %-58s exit=%s ' "${label}" "${got_exit}"
    printf '(wanted %s, text %q)\n' "${want_exit}" "${want_text}"
    printf '      %s\n' "${got_out}"
  fi
}

# Run a command, then check its exit code and the text in its output (both streams).
# Usage: run_case LABEL WANT COMMAND [ARGUMENT ...]
run_case() {
  local label="${1:?label required}"
  local want="${2:?want required}"
  local -a command=("${@:3}")
  local out
  local status=0

  out="$("${command[@]}" 2>&1)" || status="${PIPESTATUS[0]}"
  check_result "${label}" "${want}" "${status}" "${out}"
}

# Run one corpus script and check it. MODE is `clean` (only PATH is set) or `inherit`.
# NAME=value words before `--` are set for the script; words after `--` are its arguments.
# Usage: run_script MODE LABEL WANT SCRIPT [NAME=value ...] [-- ARGUMENT ...]
run_script() {
  local mode="${1:?mode required}"
  local label="${2:?label required}"
  local want="${3:?want required}"
  local script="${4:?script required}"
  local -a command=(env)
  local -a arguments=()
  local word
  local in_arguments='no'

  if [[ "${mode}" == 'clean' ]]; then
    command+=(-i "PATH=${PATH}")
  fi
  for word in "${@:5}"; do
    if [[ "${in_arguments}" == 'yes' ]]; then
      arguments+=("${word}")
    elif [[ "${word}" == '--' ]]; then
      in_arguments='yes'
    else
      command+=("${word}")
    fi
  done
  command+=(bash "${CORPUS_DIR}/${script}" "${arguments[@]}")
  run_case "${label}" "${want}" "${command[@]}"
}

# Start from an empty work directory holding the files the corpus scripts work on. In the
# configuration file the octal escape \044 writes a literal dollar sign, for the script to expand.
prepare_workspace() {
  local logs="${WORK_DIR}/logs"
  local conf="${WORK_DIR}/app.conf"

  log INFO 'preparing the work directory'
  rm -rf "${WORK_DIR:?}"
  mkdir -p "${logs}" "${WORK_DIR}/runlogs" "${WORK_DIR}/small" "${WORK_DIR}/docs"
  : > "${RESULTS_FILE}"
  printf '%2000s' '' | tr ' ' x > "${logs}/new.log"
  printf '%5000s' '' | tr ' ' x > "${logs}/big.log"
  printf 'old\n' > "${logs}/old.log"
  touch -t 202001010000 "${logs}/old.log"
  printf 'a\nb\nc\n' > "${WORK_DIR}/docs/one.txt"
  printf 'x\n' > "${WORK_DIR}/docs/two.txt"
  printf 'LOG_DIR="\044{LOG_DIR:-%s/logs}"\n' "${WORK_DIR}" > "${conf}"
  printf 'REPORT_FILE="\044{REPORT_FILE:-%s/report-from-config.txt}"\n' "${WORK_DIR}" >> "${conf}"
  printf 'KEEP_DAYS="\044{KEEP_DAYS:-30}"\n' >> "${conf}"
}

# hello.sh, the small script.
exercise_hello() {
  local -a base=(hello.sh "RUN_LOG_DIR=${WORK_DIR}/small")
  local file="${WORK_DIR}/small/hello.sh.log"

  log INFO 'exercising hello.sh'
  printf -- '-- hello.sh (small)\n'
  run_script inherit 'default' '0:Hello, world.' "${base[@]}"
  run_script inherit 'positional name' '0:Hello, Ada.' "${base[@]}" -- Ada
  run_script inherit '--help' '0:Usage: hello.sh' "${base[@]}" -- --help
  run_script inherit 'unknown option' '2:unknown option' "${base[@]}" -- --bogus
  run_case 'single appended log has 3 lines (help logs nothing)' '0:3' grep -c '' "${file}"
}

# count-lines.sh, a medium script.
exercise_count_lines() {
  local -a base=(count-lines.sh "RUN_LOG_DIR=${WORK_DIR}/runlogs")
  local nope="TARGET_DIR=${WORK_DIR}/nope"

  log INFO 'exercising count-lines.sh'
  printf -- '-- count-lines.sh (medium)\n'
  run_script inherit 'counts lines' '0:total' "${base[@]}" "TARGET_DIR=${WORK_DIR}/docs"
  run_script inherit 'TARGET_DIR missing' '2:TARGET_DIR must be set' "${base[@]}"
  run_script inherit 'failure is traced' '1:failed (status' "${base[@]}" "${nope}"
  run_script clean 'help with no environment' '0:Usage: count-lines.sh' count-lines.sh -- --help
}

# disk-check.sh, a medium script with a numeric option.
exercise_disk_check() {
  local -a base=(disk-check.sh "RUN_LOG_DIR=${WORK_DIR}/runlogs" CHECK_PATH=/)

  log INFO 'exercising disk-check.sh'
  printf -- '-- disk-check.sh (medium)\n'
  run_script inherit 'under the limit' '0:percent full.' "${base[@]}" -- --max-percent 100
  run_script inherit 'over the limit' '1:limit is 0' "${base[@]}" -- --max-percent 0
  run_script inherit 'bad number' '2:whole number' "${base[@]}" -- --max-percent abc
  run_script inherit 'CHECK_PATH missing' '2:CHECK_PATH must be set' disk-check.sh "${base[1]}"
  run_script inherit 'option needs a value' '2:needs a value' "${base[@]}" -- --max-percent
}

# rotate-logs.sh, the reference script: help, the error paths and a failure that is traced.
exercise_rotate_logs_errors() {
  local -a base=(rotate-logs.sh "RUN_LOG_DIR=${WORK_DIR}/runlogs")
  local logs="LOG_DIR=${WORK_DIR}/logs"
  local out="REPORT_FILE=${WORK_DIR}/r0.txt"

  log INFO 'exercising rotate-logs.sh, error paths'
  printf -- '-- rotate-logs.sh (reference)\n'
  run_script clean 'help with no environment' '0:Usage: rotate-logs.sh' rotate-logs.sh -- --help
  run_script clean 'LOG_DIR missing' '2:LOG_DIR must be set' "${base[@]}"
  run_script clean 'bad option' '2:unknown option' "${base[@]}" -- --nope
  run_script clean 'bad value' '2:whole number' "${base[@]}" "${logs}" "${out}" -- --keep-days abc
}

# rotate-logs.sh, the reference script: a normal run, and the configuration file route.
exercise_rotate_logs_runs() {
  local -a base=(rotate-logs.sh "RUN_LOG_DIR=${WORK_DIR}/runlogs")
  local logs="LOG_DIR=${WORK_DIR}/logs"
  local out="REPORT_FILE=${WORK_DIR}/report.txt"
  local nope="LOG_DIR=${WORK_DIR}/nope"

  log INFO 'exercising rotate-logs.sh, normal runs'
  run_script clean 'normal run compresses 1' '0:Compressing 1 log.' "${base[@]}" "${logs}" "${out}"
  run_case 'old.log was compressed' '0:old.log.gz' ls "${WORK_DIR}/logs"
  run_case 'report lists the largest logs' '0:big.log' cat "${WORK_DIR}/report.txt"
  out="REPORT_FILE=${WORK_DIR}/r1.txt"
  run_script clean 'failure is traced' '1:in compress_old' "${base[@]}" "${nope}" "${out}"
  base+=("CONFIG_FILE=${WORK_DIR}/app.conf")
  run_script clean 'config file supplies values' '0:Nothing to compress' "${base[@]}"
  run_case 'report came from the config value' '0:report-from-config.txt' ls "${WORK_DIR}"
  out="REPORT_FILE=${WORK_DIR}/report-from-env.txt"
  run_script clean 'environment wins over config' '0:Nothing to compress' "${base[@]}" "${out}"
  run_case 'report came from the environment value' '0:report-from-env.txt' ls "${WORK_DIR}"
}

# whole-script-proof.sh, the large script.
exercise_whole_script_proof() {
  local -a base=(whole-script-proof.sh "RUN_LOG_DIR=${WORK_DIR}/runlogs")
  local docs="SCAN_DIR=${WORK_DIR}/docs"
  local nope="SCAN_DIR=${WORK_DIR}/nope"
  local script='whole-script-proof.sh'
  local report="REPORT_FILE=${WORK_DIR}/proof-r0.txt"
  local pattern='*.[A-Za-z0-9][A-Za-z0-9][A-Za-z0-9][A-Za-z0-9][A-Za-z0-9][A-Za-z0-9]'
  local text

  log INFO 'exercising whole-script-proof.sh'
  printf -- '-- whole-script-proof.sh (large)\n'
  run_script clean 'help with no environment' '0:Usage: whole-script-proof.sh' "${script}" -- --help
  run_script clean 'SCAN_DIR missing' '2:SCAN_DIR must be set' "${base[@]}"
  run_script clean 'bad value' '2:whole number' "${base[@]}" "${docs}" "${report}" -- --top abc
  report="REPORT_FILE=${WORK_DIR}/proof-r1.txt"
  run_script clean 'not a directory' '2:not a directory' "${base[@]}" "${nope}" "${report}"
  report="REPORT_FILE=${WORK_DIR}/proof-report.txt"
  run_script clean 'totals lines by type' '0:txt 4' "${base[@]}" "${docs}" "${report}"
  run_case 'report lists the largest file' '0:one.txt' cat "${WORK_DIR}/proof-report.txt"
  text="$(find "${WORK_DIR}" -mindepth 1 -maxdepth 1 -name "${pattern}")"
  if [[ -z "${text}" ]]; then
    check_result 'no leftover temporary files' '0:OK' 0 'OK'
  else
    check_result 'no leftover temporary files' '0:OK' 0 'LEFTOVER'
  fi
}

# Print the platform, so a result can be tied to the machine it came from. Bash itself says what
# it was built for (for example aarch64-apple-darwin27.0.0).
print_platform() {
  log INFO 'printing the platform'
  printf '== %s | bash %s | ' "${BASH_VERSINFO[5]}" "${BASH_VERSION}"
  printf '%s %s\n' "$(command -v find)" "$(command -v sort)"
}

# Print how many run logs the corpus scripts wrote, then the totals. Fails if any check failed.
summarise_results() {
  local line
  local passed=0
  local failed=0
  local run_logs

  log INFO 'summarising the results'
  run_logs="$(find "${WORK_DIR}/runlogs" -type f | wc -l)"
  printf -- '-- run log files written (medium and large): %s\n' "${run_logs// /}"
  while IFS= read -r line; do
    if [[ "${line}" == 'PASS' ]]; then
      passed=$(( passed + 1 ))
    else
      failed=$(( failed + 1 ))
    fi
  done < "${RESULTS_FILE}"
  printf '== %d passed, %d failed\n' "${passed}" "${failed}"
  if (( failed > 0 )); then
    die 1 "${failed} check(s) failed"
  fi
}

# Script entry point.
main() {
  start_run_log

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
  require_commands cat date find mkdir mktemp rm touch tr wc
  print_platform
  prepare_workspace
  exercise_hello
  exercise_count_lines
  exercise_disk_check
  exercise_rotate_logs_errors
  exercise_rotate_logs_runs
  exercise_whole_script_proof
  summarise_results
}

trap 'on_error "${LINENO}" "${BASH_COMMAND}"' ERR
trap cleanup EXIT

main "$@"
