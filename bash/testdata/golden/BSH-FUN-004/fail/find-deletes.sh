list_old() {
  find "${dir}" -name '*.log' -delete
}

count_old() {
  find "${dir}" -name '*.log' -exec rm {} +
}
