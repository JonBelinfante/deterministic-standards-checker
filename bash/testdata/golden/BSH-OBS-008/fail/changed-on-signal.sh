on_signal() {
  exit 1
}

# Install the traps for the signals that end a run (INT, TERM, HUP); call it after the two traps.
trap_signals() {
  local name

  for name in INT TERM HUP; do
    trap "on_signal ${name}" "${name}"
  done
}

trap 'on_error "${LINENO}" "${BASH_COMMAND}"' ERR
trap cleanup EXIT

trap_signals

main "$@"
