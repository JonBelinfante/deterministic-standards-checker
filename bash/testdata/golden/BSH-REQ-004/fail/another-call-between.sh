# Requires: awk
main() {
  while (( $# > 0 )); do
    shift
  done
  work
  require_commands awk
}
