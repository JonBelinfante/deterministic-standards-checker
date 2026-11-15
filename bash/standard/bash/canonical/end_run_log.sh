# Reference text for the canonical block 'end_run_log'. Comments are ignored when a script is compared with it.
# Remove the temporary paths of the run, write the last log line, and say where the log is.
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
