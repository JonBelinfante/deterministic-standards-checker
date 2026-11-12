main() {
  while (( $# != 0 )); do
    case "${1}" in
      *)
        shift
        ;;
    esac
  done
}
