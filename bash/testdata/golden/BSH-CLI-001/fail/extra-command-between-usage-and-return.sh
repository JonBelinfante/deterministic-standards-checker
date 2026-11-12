main() {
  while (( $# > 0 )); do
    case "${1}" in
      -h | --help)
        usage
        log INFO x
        return 0
        ;;
    esac
  done
}
