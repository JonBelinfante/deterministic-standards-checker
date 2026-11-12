f() {
  :
}
trap cleanup EXIT
trap '' INT
main "$@"
