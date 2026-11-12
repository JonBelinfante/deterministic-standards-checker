readonly A="${A:-}"
check_environment() {
  if [[ -z "${A}" ]]; then
    die 2 'A must be set'
  fi
}
main() {
  check_environment
}
