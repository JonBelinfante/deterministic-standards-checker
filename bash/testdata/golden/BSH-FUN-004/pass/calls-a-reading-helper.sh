check_all() {
  get_total
  read_file
}

get_total() {
  wc -l < "${file}"
}

read_file() {
  cat "${file}"
}
