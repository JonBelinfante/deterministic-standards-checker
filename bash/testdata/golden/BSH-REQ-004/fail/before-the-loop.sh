# Requires: awk
main() {
  require_commands awk
  while (( $# > 0 )); do
    shift
  done
}
