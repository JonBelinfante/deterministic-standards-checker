f() {
  local tmp

  tmp="$(mktemp)" || die 1 "no temporary file"
  CLEANUP_PATHS+=("${tmp}")
}
