cleanup() {
  local status="${?}"
  echo "${status}"
}
trap cleanup EXIT
