f() {
  local x
  x="$(
    if true; then
      echo a
    else
        echo b
    fi
  )"
  echo "${x}"
}
