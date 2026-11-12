check_cache() {
  rm -rf "${dir}"
}

get_status() {
  rmdir "${dir}"
}

show_state() {
  unlink "${file}"
}

list_files() {
  shred "${file}"
}

print_log() {
  truncate -s 0 "${file}"
}
