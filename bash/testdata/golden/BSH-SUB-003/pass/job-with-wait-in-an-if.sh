f() {
  local pid

  cmd &
  pid=$!
  if ! wait "${pid}"; then
    die 1 failed
  fi
}
