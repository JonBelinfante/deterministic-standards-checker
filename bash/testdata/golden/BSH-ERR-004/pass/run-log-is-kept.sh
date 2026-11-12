start_run_log() {
  RUN_LOG="$(mktemp "${RUN_LOG_DIR}/x.XXXXXX")"
  log INFO started
}
