f() {
  local tmp

  tmp="$(mktemp)"
  for item in a b; do
    echo "${item}" >>"${tmp}"
  done
}
