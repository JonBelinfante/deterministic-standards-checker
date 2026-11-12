readonly RUN_LOG="${RUN_LOG_DIR}/${SCRIPT_NAME}.log"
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
