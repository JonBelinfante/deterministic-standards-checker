# Requires: awk sed
main() {
  local x

  start_run_log
  while (( $# > 0 )); do
    shift
  done
  (( $# == 0 )) || die 2 'extra'
  check_environment
  require_commands awk sed
  work
}
