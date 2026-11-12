f() {
  local pid

  cmd &
  pid=$!
  wait "${pid}" || die 1 failed
}
