main() {
  case "${1:-}" in
    -*)
      die 2 "unknown option: ${1} (try --help)"
      ;;
    -h | --help)
      usage
      ;;
    *)
      greet "${1:-world}"
      ;;
  esac
}
