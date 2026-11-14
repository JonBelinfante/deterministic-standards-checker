# Reference text for the canonical block 'cleanup'. Comments are ignored when a script is compared with it.
# Record how the run ended, then remove temporary files created by this script.
cleanup() {
  local status="${?}"

  log INFO "finished with status ${status}"
  if (( ${#CLEANUP_PATHS[@]} > 0 )); then
    rm -rf -- "${CLEANUP_PATHS[@]:?no paths to remove}"
  fi
}
