readonly keep_days="${keep_days:-14}"
check_environment() {
  require_integer keep_days "${keep_days}"
}
main() {
  find . -mtime "+${keep_days}"
}
