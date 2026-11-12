main() {
  local keep_days

  case "${1}" in
    --keep-days)
      keep_days="${2}"
      ;;
  esac
  find . -mtime "+${keep_days}"
  require_integer keep_days "${keep_days}"
}
