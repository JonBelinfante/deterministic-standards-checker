# Exit codes: 0 ok, 1 failure, 2 usage, 3 not found
readonly EXIT_NOT_FOUND=3
f() {
  return 0
  return 1
  return "${EXIT_NOT_FOUND}"
  exit 2
}
