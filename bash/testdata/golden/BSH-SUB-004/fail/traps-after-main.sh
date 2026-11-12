f() {
  :
}
trap cleanup EXIT
main "$@"
trap 'on_error "${LINENO}" "${BASH_COMMAND}"' ERR
