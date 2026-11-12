f() {
  cmd &
  pid=$!
  wait "${pid}" || die 1 x
}
