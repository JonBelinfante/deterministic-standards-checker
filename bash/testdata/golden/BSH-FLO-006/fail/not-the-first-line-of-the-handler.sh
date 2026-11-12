cleanup() {
  echo x
  local status="${?}"
}
trap cleanup EXIT
