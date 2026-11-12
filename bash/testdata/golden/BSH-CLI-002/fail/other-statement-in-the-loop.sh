main() {
  while (( $# > 0 )); do
    log INFO x
    case "${1}" in
      *)
        shift
        ;;
    esac
  done
}
