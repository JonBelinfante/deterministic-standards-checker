f() {
  cmd &
  local pid
  pid=$!
  wait "${pid}" || die 1 x
}
