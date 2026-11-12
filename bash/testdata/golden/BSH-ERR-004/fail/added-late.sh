f() {
  local tmp

  tmp="$(mktemp)"
  echo x
  CLEANUP_PATHS+=("${tmp}")
}
