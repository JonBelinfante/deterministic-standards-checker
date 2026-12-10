make_tmp() {
  local tmp

  tmp="$(mktemp)"
  CLEANUP_PATHS+=("${tmp}")
}

f() {
  make_tmp | cat
}
