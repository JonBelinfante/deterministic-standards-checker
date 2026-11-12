work() {
  local d="${1}"

  log INFO 'working'
  ls "${d}"
}
main() {
  work x
}
