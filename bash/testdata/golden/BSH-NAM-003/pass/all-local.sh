f() {
  local line
  local -a items=()

  for line in a b; do
    items+=("${line}")
  done
}
