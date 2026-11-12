readonly OUT_DIR="${OUT_DIR:-}"
f() {
  local x="${OUT_DIR}"
  echo "${x}" "${1}" "${BASH_SOURCE[0]}"
}
