start_run_log() {
  RUN_LOG="$(mktemp)"
  CLEANUP_PATHS+=("${RUN_LOG}")
}
