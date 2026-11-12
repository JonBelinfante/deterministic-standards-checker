f() {
  (( $# > 0 )) || return 1
  shift
}
