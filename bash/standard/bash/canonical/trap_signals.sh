# Reference text for the canonical block 'trap_signals'. Comments are ignored when a script is compared with it.
# Install the traps for the signals that end a run (INT, TERM, HUP); call it after the two traps.
trap_signals() {
  local name

  for name in INT TERM HUP; do
    trap "on_signal ${name}" "${name}"
  done
}
