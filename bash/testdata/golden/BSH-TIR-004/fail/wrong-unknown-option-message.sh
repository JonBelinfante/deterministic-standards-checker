main() {
  case "${1:-}" in
    -h | --help)
      usage
      ;;
    -*)
      die 2 "bad option"
      ;;
    *)
      greet "${1:-world}"
      ;;
  esac
}
