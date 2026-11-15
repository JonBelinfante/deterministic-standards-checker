# Handle a signal that ends the run: say which one, then stop with the status a shell gives it.
on_signal() {
  local name="${1:?signal name required}"
  local number

  number="$(kill -l "${name}")"
  die "$(( 128 + number ))" "interrupted by SIG${name}"
}

trap_signals() {
  trap ':' INT
}

trap 'on_error "${LINENO}" "${BASH_COMMAND}"' ERR
trap cleanup EXIT

trap_signals

main "$@"
