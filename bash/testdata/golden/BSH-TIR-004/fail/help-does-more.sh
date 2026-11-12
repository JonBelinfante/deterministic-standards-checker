main() {
  case "${1:-}" in
    -h | --help)
      usage
      return 0
      ;;
    -*)
      die 2 "unknown option: ${1} (try --help)"
      ;;
    *)
      greet "${1:-world}"
      ;;
  esac
}
