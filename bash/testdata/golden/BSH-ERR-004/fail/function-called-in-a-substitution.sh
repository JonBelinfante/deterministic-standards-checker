make_tmp() {
  local tmp

  tmp="$(mktemp)"
  CLEANUP_PATHS+=("${tmp}")
  printf '%s\n' "${tmp}"
}

f() {
  local path

  path="$(make_tmp)"
}
