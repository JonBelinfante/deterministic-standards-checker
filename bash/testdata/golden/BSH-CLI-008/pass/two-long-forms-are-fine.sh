main() {
  while (( $# > 0 )); do
    case "${1}" in
      --keep | --retain)
        k=1
        ;;
    esac
  done
}
