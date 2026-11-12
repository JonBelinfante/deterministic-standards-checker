#!/usr/bin/env bash
readonly SCRIPT_NAME="$(basename "$0")"
log() {
  local level="${1:?level required}"
  local message="${2:?message required}"
  local line
  line="$(date -u +%Y-%m-%dT%H:%M:%SZ) ${level} ${message}"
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
usage() {
  cat <<'USAGE'
Usage: x
USAGE
}
