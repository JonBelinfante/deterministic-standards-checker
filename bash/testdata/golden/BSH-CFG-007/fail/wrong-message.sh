readonly A="${A:-}"
check_environment() {
  if [[ -z "${A}" ]]; then
    die 2 'A is missing'
  fi
}
main() {
  check_environment
}
