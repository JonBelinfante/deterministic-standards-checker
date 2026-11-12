f() {
  local pid

  cmd &
  pid=$!
  while wait "${pid}"; do
    :
  done
}
