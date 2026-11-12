check_cache() {
  purge
}

purge() {
  wipe
}

wipe() {
  rm -f "${file}"
}
