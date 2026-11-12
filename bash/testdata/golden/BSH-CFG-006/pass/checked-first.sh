main() {
  local keep_days
  keep_days="${2}"
  require_integer keep_days "${keep_days}"
  find . -mtime "+${keep_days}"
}
case "${1}" in
  --keep-days)
    keep_days="${2}"
    ;;
esac
