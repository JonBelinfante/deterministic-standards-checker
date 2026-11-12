check_config() {
  grep -q key "${file}"
}

get_total() {
  wc -l < "${file}"
}
