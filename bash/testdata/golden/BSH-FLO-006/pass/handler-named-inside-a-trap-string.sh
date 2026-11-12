h() {
  local s="${?}"
}
trap 'h "${LINENO}"' ERR
