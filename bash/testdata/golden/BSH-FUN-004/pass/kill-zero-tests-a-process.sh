is_running() {
  kill -0 "${pid}"
}

list_signals() {
  kill -l
}
