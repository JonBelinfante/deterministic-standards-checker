# Reference text for the canonical block 'cleanup'. Comments are ignored when a script is compared with it.
# Record how the run ended: the EXIT handler.
cleanup() {
  local status="${?}"

  end_run_log "${status}"
}
