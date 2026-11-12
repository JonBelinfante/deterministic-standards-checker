check_tools() {
  command -v docker
}

is_installed() {
  command -v "${1}"
}
