main() {
  while (( $# > 0 )); do
    case "${1}" in
      --utf8-mode)
        k=1
        ;;
    esac
  done
}
