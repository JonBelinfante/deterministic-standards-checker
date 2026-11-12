f() {
  local pid

  cmd &
  pid=$!
  wait "${other}" || die 1 x
}
