readonly LOG_DIR="${LOG_DIR:-}"
check_environment() {
  if [[ -z "${LOG_DIR}" ]]; then
    die 2 'LOG_DIR must be set'
  fi
}
main() {
  while (( $# > 0 )); do
    shift
  done
  check_environment
}
