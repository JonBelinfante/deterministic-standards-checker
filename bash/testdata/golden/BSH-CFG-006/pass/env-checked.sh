readonly KEEP_DAYS="${KEEP_DAYS:-14}"
check_environment() {
  require_integer KEEP_DAYS "${KEEP_DAYS}"
}
main() {
  find . -mtime "+${KEEP_DAYS}"
}
