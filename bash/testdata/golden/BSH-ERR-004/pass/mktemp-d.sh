f() {
  local tmp

  tmp="$(mktemp -d)"
  CLEANUP_PATHS+=("${tmp}")
}
