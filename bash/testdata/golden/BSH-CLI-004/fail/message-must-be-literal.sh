main() {
  while (( $# > 0 )); do
    case "${1}" in
      --keep)
        (( $# >= 2 )) || die 2 "${x}"
        k="${2}"
        ;;
    esac
  done
}
