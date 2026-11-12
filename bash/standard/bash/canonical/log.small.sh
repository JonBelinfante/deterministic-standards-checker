# Reference text for the canonical block 'log (small form)'. Comments are ignored when a script is compared with it.
# Append a line to the log and, for WARN and ERROR, to standard error.
log() {
  local level="${1:?level required}"
  local message="${2:?message required}"
  local line

  line="$(date -u +%Y-%m-%dT%H:%M:%SZ) ${level} ${message}"
  printf '%s\n' "${line}" >> "${RUN_LOG}"
  if [[ "${level}" != 'INFO' ]]; then
    printf '%s: %s\n' "${SCRIPT_NAME}" "${line}" >&2
  fi
}
