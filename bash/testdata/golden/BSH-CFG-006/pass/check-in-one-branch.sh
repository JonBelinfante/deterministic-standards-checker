readonly KEEP_DAYS="${KEEP_DAYS:-14}"
check_environment() {
  if [[ "${STRICT:-}" == "yes" ]]; then
    require_integer KEEP_DAYS "${KEEP_DAYS}"
  fi
}
main() {
  find . -mtime "+${KEEP_DAYS}"
}
