main() {
  while (( $# > 0 )); do
    case "${1}" in
      --verbose)
        v=1
        shift
        ;;
    esac
  done
}
