f() {
  local tmp

  tmp="$(mktemp)"
  CLEANUP_PATHS+=("${tmp}")
  for item in a b; do
    echo "${item}" >>"${tmp}"
  done
}
