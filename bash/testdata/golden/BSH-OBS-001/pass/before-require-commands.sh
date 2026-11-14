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
main() {
  local a
  start_run_log
  require_commands awk
}
