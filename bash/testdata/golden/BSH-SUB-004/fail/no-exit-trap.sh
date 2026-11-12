f() {
  :
}
trap 'on_error "${LINENO}" "${BASH_COMMAND}"' ERR
main "$@"
