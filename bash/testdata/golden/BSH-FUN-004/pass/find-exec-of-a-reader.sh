count_lines() {
  find "${dir}" -name '*.txt' -exec wc -l {} +
}

list_old() {
  find "${dir}" -name '*.log' -print
}
