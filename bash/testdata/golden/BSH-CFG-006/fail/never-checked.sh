main() {
  local retry_count

  case "${1}" in
    --retry-count)
      retry_count="${2}"
      ;;
  esac
  sleep "${retry_count}"
}
