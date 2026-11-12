f() {
  local dir="${1:?directory required}"
  local n="${2:-3}"
  g "$@"
  for a in "$@"; do
    echo "${a}"
  done
}
