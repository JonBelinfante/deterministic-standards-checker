main() {
  case "${1:-}" in
    -h | --help)
      usage
      return 0
      ;;
  esac
}
