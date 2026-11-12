main() {
  while (( $# > 0 )); do
    case "${1}" in
      -k | -K | --keep)
        k=1
        ;;
    esac
  done
}
