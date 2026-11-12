on_error() {
  :
}
trap 'on_error "${LINENO}" "${BASH_COMMAND}"' ERR
