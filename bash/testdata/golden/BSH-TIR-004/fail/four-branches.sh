main() {
  case "${1:-}" in
    -h | --help)
      usage
      ;;
    -*)
      die 2 "unknown option: ${1} (try --help)"
      ;;
    --x)
      :
      ;;
    *)
      greet "${1:-world}"
      ;;
  esac
}
