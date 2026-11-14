# Requires: awk
main() {
  while (( $# > 0 )); do
    shift
  done
  require_commands 'awk'
}
