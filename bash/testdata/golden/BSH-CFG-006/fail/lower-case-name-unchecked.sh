readonly keep_days="${keep_days:-14}"
check_environment() {
  :
}
main() {
  find . -mtime "+${keep_days}"
}
