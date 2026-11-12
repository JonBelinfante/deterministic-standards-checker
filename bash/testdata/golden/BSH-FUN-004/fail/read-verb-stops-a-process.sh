check_service() {
  kill "${pid}"
}

get_state() {
  pkill worker
}

list_jobs() {
  killall worker
}
