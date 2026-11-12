f() {
  :
}
trap 'on_error "${LINENO}" "${BASH_COMMAND}"' ERR
trap cleanup EXIT
main "$@"
