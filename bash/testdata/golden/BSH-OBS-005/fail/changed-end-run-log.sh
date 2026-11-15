end_run_log() {
  local status="${1:?status required}"

  log INFO "done ${status}"
}

cleanup() {
  local status="${?}"

  end_run_log "${status}"
}
