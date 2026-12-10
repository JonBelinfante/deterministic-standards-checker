# python-kind: library
"""The canonical blocks that every script copies from the standard.

This is the reference text of those pieces. The same text is in
standard/bash/canonical/*.sh (comments there are ignored when a script
is compared). tests/test_canonical.py keeps the two in step.
"""
from __future__ import annotations

__all__ = ["BLOCKS"]

BLOCKS = {
    "cleanup": r"""
cleanup() {
  local status="${?}"
  end_run_log "${status}"
}
""",
    "die": r"""
die() {
  local status="${1:?status required}"
  local message="${2:?message required}"
  log ERROR "${message}"
  exit "${status}"
}
""",
    "end_run_log": r"""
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
""",
    "interactive": r"""
readonly TERM="${TERM:-dumb}"
require_terminal() {
local message="${1:?message required}"
if ! : 2> /dev/null < /dev/tty; then
die 2 "no terminal to ask: ${message} (use --yes)"
fi
}
ask() {
local message="${1:?message required}"
local default="${2:?default required}"
local answer=''
require_terminal "${message}"
printf '%s [%s] ' "${message}" "${default}" > /dev/tty
read -r answer < /dev/tty || answer=''
printf '%s\n' "${answer:-${default}}"
}
confirm() {
local assume="${1:?assume required}"
local message="${2:?message required}"
local answer=''
if [[ "${assume}" == '1' ]]; then
return 0
fi
require_terminal "${message}"
printf '%s [y/N] ' "${message}" > /dev/tty
read -r answer < /dev/tty || answer=''
case "${answer}" in
y | Y | yes | YES | Yes)
return 0
;;
*)
return 1
;;
esac
}
paint() {
local colour="${1:?colour required}"
local text="${2:?text required}"
local code
case "${colour}" in
red)
code='31'
;;
green)
code='32'
;;
yellow)
code='33'
;;
bold)
code='1'
;;
*)
die 2 "unknown colour: ${colour}"
;;
esac
if [[ -t 1 && ! -v NO_COLOR && "${TERM}" != 'dumb' ]]; then
printf '\033[%sm%s\033[0m\n' "${code}" "${text}"
else
printf '%s\n' "${text}"
fi
}
""",
    "log": r"""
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
""",
    "log.small": r"""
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
""",
    "on_error": (
        r"""
on_error() {
  local status="${?}"
  local line_no="${1:?line required}"
  local command_text="${2:?command required}"
  local where="${FUNCNAME[1]:-main}"
  log ERROR "failed (status ${status}) """
        r"""at line ${line_no} in ${where}: ${command_text}"
}
"""
    ),
    "on_signal": r"""
on_signal() {
  local name="${1:?signal name required}"
  local number
  number="$(kill -l "${name}")"
  die "$(( 128 + number ))" "interrupted by SIG${name}"
}
""",
    "require_commands": r"""
require_commands() {
  local cmd
  for cmd in "$@"; do
    command -v "${cmd}" > /dev/null || die 1 "missing required command: ${cmd}"
  done
}
""",
    "require_integer": r"""
require_integer() {
  local name="${1:?name required}"
  local value="${2:?value required}"
  if [[ ! "${value}" =~ ${INTEGER_PATTERN} ]]; then
    die 2 "${name} must be a whole number, got: ${value}"
  fi
}
""",
    "runtime": (
        r"""
readonly RUN_LOG_DIR="${RUN_LOG_DIR:-${TMPDIR:-/tmp}}"
readonly INTEGER_PATTERN='^[0-9]+$'
declare RUN_LOG=''
declare -a CLEANUP_PATHS=()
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
die() {
  local status="${1:?status required}"
  local message="${2:?message required}"
  log ERROR "${message}"
  exit "${status}"
}
on_error() {
  local status="${?}"
  local line_no="${1:?line required}"
  local command_text="${2:?command required}"
  local where="${FUNCNAME[1]:-main}"
  log ERROR "failed (status ${status}) """
        r"""at line ${line_no} in ${where}: ${command_text}"
}
require_commands() {
  local cmd
  for cmd in "$@"; do
    command -v "${cmd}" > /dev/null || die 1 "missing required command: ${cmd}"
  done
}
require_integer() {
  local name="${1:?name required}"
  local value="${2:?value required}"
  if [[ ! "${value}" =~ ${INTEGER_PATTERN} ]]; then
    die 2 "${name} must be a whole number, got: ${value}"
  fi
}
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
cleanup() {
  local status="${?}"
  end_run_log "${status}"
}
on_signal() {
  local name="${1:?signal name required}"
  local number
  number="$(kill -l "${name}")"
  die "$(( 128 + number ))" "interrupted by SIG${name}"
}
trap_signals() {
  local name
  for name in INT TERM HUP; do
    trap "on_signal ${name}" "${name}"
  done
}
"""
    ),
    "start_run_log": r"""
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
""",
    "trap_signals": r"""
trap_signals() {
  local name
  for name in INT TERM HUP; do
    trap "on_signal ${name}" "${name}"
  done
}
""",
    "trap-err": r"""
trap 'on_error "${LINENO}" "${BASH_COMMAND}"' ERR
""",
    "trap-exit": r"""
trap cleanup EXIT
""",
    "version-guard": r"""
if (( BASH_VERSINFO[0] * 100 + BASH_VERSINFO[1] < 500 )); then
  printf '%s requires Bash 5.0 or later\n' "${0##*/}" >&2
  exit 1
fi
""",
}
