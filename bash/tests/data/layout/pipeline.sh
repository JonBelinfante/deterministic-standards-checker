f() {
  if true; then
    cat file |
      sort |
    uniq
  fi
}
