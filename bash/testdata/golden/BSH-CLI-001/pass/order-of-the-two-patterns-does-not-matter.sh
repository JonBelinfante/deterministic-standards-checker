main() {
  while (( $# > 0 )); do
    case "${1}" in
      --help | -h)
        usage
        return 0
        ;;
    esac
  done
}
