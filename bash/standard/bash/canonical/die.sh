# Reference text for the canonical block 'die'. Comments are ignored when a script is compared with it.
# Log an error, then exit with the given status.
die() {
  local status="${1:?status required}"
  local message="${2:?message required}"

  log ERROR "${message}"
  exit "${status}"
}
