readonly KEEP_DAYS="${KEEP_DAYS:-14}"
main() {
  find . -mtime "+${KEEP_DAYS}"
}
