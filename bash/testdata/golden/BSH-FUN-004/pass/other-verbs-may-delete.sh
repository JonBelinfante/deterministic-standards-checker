remove_cache() {
  rm -rf "${dir}"
}

cleanup() {
  rm -f "${file}"
}

stop_server() {
  kill "${pid}"
}

run_script() {
  eval "${text}"
}

check_total() {
  wc -l
}
