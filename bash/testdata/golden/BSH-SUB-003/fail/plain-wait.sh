f() {
  local pid

  cmd &
  pid=$!
  wait "${pid}"
}
