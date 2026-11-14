# Reference text for the canonical block 'start_run_log'. Comments are ignored when a script is compared with it.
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
