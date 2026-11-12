main() {
  case "${1:-}" in
    -h | --help)
      usage
      ;;
    *)
      :
      ;;
  esac
}
