cleanup() {
  local status="${?}"
  log INFO "finished with status ${status}"
  if (( ${#CLEANUP_PATHS[@]} > 0 )); then
    rm -rf -- "${CLEANUP_PATHS[@]:?no paths to remove}"
  fi
}
