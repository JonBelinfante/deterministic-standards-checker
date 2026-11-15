#!/usr/bin/env bash
# script-kind: executable
# Purpose: Build the Claude plugin, add its marketplace, install it, then check it is installed.
# Usage: plugin-installer.sh [-h | --help]
# Requires: cat claude date id make mktemp mv python3 rm
# Exit codes: 0 success, 1 failure, 2 usage or configuration error
set -Eeuo pipefail

if (( BASH_VERSINFO[0] * 100 + BASH_VERSINFO[1] < 500 )); then
  printf '%s requires Bash 5.0 or later\n' "${0##*/}" >&2
  exit 1
fi

shopt -s inherit_errexit

# Environment: all values are optional.
# MARKETPLACE_ROOT is the folder the marketplace is built under (default: HOME).
# RUN_LOG_DIR defaults to the temporary directory.
readonly MARKETPLACE_ROOT="${MARKETPLACE_ROOT:-${HOME}}"
readonly RUN_LOG_DIR="${RUN_LOG_DIR:-${TMPDIR:-/tmp}}"

readonly SCRIPT_NAME="${0##*/}"
readonly MARKETPLACE_DIR="${MARKETPLACE_ROOT}/.claude/local-marketplaces/bashcheck"
readonly MARKETPLACE_NAME='bashcheck'
readonly PLUGIN_ID='bash-standard@bashcheck'
readonly PLUGIN_MANIFEST='plugin/.claude-plugin/plugin.json'
readonly SAMPLE_ROOT='testdata/comfort'
readonly SAMPLE_SCRIPT='testdata/comfort/hello.sh'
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
Usage: plugin-installer.sh [-h | --help]

Build the Claude plugin into a local marketplace folder, add that marketplace to Claude
Code, install the plugin from it, and then check the result. Run it from the bash/ folder.
The claude command must be on your PATH.

Steps:
  1. make plugin-install: build the plugin and the marketplace into that folder
  2. claude plugin marketplace add (or update, if it is already added)
  3. claude plugin install bash-standard@bashcheck (an installed copy is replaced)
  4. run the installed check.py on a reference script: it must report that it conforms
  5. claude plugin list: the plugin must be listed and enabled

Environment:
  MARKETPLACE_ROOT  folder to build under (default: HOME); the marketplace goes in
                    MARKETPLACE_ROOT/.claude/local-marketplaces/bashcheck
  RUN_LOG_DIR      directory for this run's log file (default: temporary directory)

Then run /reload-plugins in any Claude Code session that is already open.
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

# Create this run's log file in RUN_LOG_DIR and say which execution it records.
start_run_log() {
  local stamp
  local cmd
  local final
  local user
  local arg
  local names=''
  local others=0

  for cmd in date id mktemp mv; do
    command -v "${cmd}" > /dev/null || die 1 "missing required command: ${cmd}"
  done
  stamp="$(date -u +%Y%m%dT%H%M%SZ)"
  RUN_LOG="$(mktemp "${RUN_LOG_DIR}/${SCRIPT_NAME}-${stamp}-$$.XXXXXX")"
  final="${RUN_LOG%.*}.log"
  mv -- "${RUN_LOG}" "${final}"
  RUN_LOG="${final}"
  user="$(id -un 2> /dev/null || id -u)"
  log INFO "started ${SCRIPT_NAME} (process $$)"
  log INFO "user ${user} on host ${HOSTNAME}"
  log INFO "directory ${PWD}, script ${0}"
  for arg in "$@"; do
    if [[ "${arg}" == --* ]]; then
      names+=" ${arg%%=*}"
    elif [[ "${arg}" == -?* ]]; then
      names+=" ${arg:0:2}"
    else
      others=$(( others + 1 ))
    fi
  done
  log INFO "options${names:- none} (${others} other arguments)"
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

# Handle a signal that ends the run: say which one, then stop with the status a shell gives it.
on_signal() {
  local name="${1:?signal name required}"
  local number

  number="$(kill -l "${name}")"
  die "$(( 128 + number ))" "interrupted by SIG${name}"
}

# Install the traps for the signals that end a run (INT, TERM, HUP); call it after the two traps.
trap_signals() {
  local name

  for name in INT TERM HUP; do
    trap "on_signal ${name}" "${name}"
  done
}

# Fail early if this is not the bash/ folder of the repository.
check_location() {
  log INFO 'checking that this is the bash/ folder'
  [[ -f "${PLUGIN_MANIFEST}" ]] || die 2 'run this from the bash/ folder of the repository'
}

# Print what a command printed when it listed the installed plugins, as JSON.
list_plugins() {
  claude plugin list --json
}

# Print what is in the listing after the entry for the plugin, or nothing when it is not listed.
entry_of_plugin() {
  local listing="${1:?listing required}"
  local marker="\"id\": \"${PLUGIN_ID}\""

  if [[ "${listing}" == *"${marker}"* ]]; then
    printf '%s\n' "${listing#*"${marker}"}"
  fi
}

# Print the folder the installed copy of the plugin is in.
find_install_path() {
  local entry
  local rest

  entry="$(entry_of_plugin "$(list_plugins)")"
  [[ -n "${entry}" ]] || die 1 "${PLUGIN_ID} is not in the plugin list"
  rest="${entry#*\"installPath\": \"}"
  printf '%s\n' "${rest%%\"*}"
}

# Build the plugin and its marketplace into MARKETPLACE_DIR.
build_marketplace() {
  log INFO 'building the plugin and its marketplace'
  make plugin-install PLUGIN_DIR="${MARKETPLACE_DIR}"
}

# Add the marketplace to Claude Code, or refresh it when it is already added.
add_marketplace() {
  local known

  log INFO 'adding the marketplace'
  known="$(claude plugin marketplace list --json)"
  if [[ "${known}" == *"\"name\": \"${MARKETPLACE_NAME}\""* ]]; then
    claude plugin marketplace update "${MARKETPLACE_NAME}"
  else
    claude plugin marketplace add "${MARKETPLACE_DIR}"
  fi
}

# Install the plugin from the marketplace, replacing a copy that is already installed.
install_from_marketplace() {
  local entry

  log INFO 'installing the plugin from the marketplace'
  entry="$(entry_of_plugin "$(list_plugins)")"
  if [[ -n "${entry}" ]]; then
    claude plugin uninstall "${PLUGIN_ID}" --keep-data
  fi
  claude plugin install "${PLUGIN_ID}"
}

# Run the installed check.py on a reference script: it must say the script conforms.
run_installed_check() {
  local install_path
  local result

  log INFO 'running the installed check.py on a reference script'
  install_path="$(find_install_path)"
  if ! result="$(python3 -B "${install_path}/bin/check.py" --plan --root "${SAMPLE_ROOT}" \
    "${SAMPLE_SCRIPT}")"; then
    die 1 "the installed check.py did not accept ${SAMPLE_SCRIPT}: ${result}"
  fi
  if [[ "${result}" != *'conforms to the Bash standard'* ]]; then
    die 1 "unexpected output from check.py: ${result}"
  fi
  printf 'check.py in %s: %s\n' "${install_path}" "${result%%.*}."
}

# Confirm that claude plugin list shows the plugin, enabled.
confirm_listed() {
  local entry

  log INFO 'confirming the plugin is listed and enabled'
  entry="$(entry_of_plugin "$(list_plugins)")"
  [[ -n "${entry}" ]] || die 1 "${PLUGIN_ID} is not in claude plugin list"
  if [[ "${entry%%\"installPath\"*}" != *'"enabled": true'* ]]; then
    die 1 "${PLUGIN_ID} is listed but not enabled"
  fi
  printf 'claude plugin list: %s is installed and enabled\n' "${PLUGIN_ID}"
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
  require_commands cat claude date id make mktemp mv python3 rm
  check_location
  build_marketplace
  add_marketplace
  install_from_marketplace
  run_installed_check
  confirm_listed
  printf 'Done. Run /reload-plugins in any Claude Code session that is already open.\n'
}

trap 'on_error "${LINENO}" "${BASH_COMMAND}"' ERR
trap cleanup EXIT

trap_signals

main "$@"
