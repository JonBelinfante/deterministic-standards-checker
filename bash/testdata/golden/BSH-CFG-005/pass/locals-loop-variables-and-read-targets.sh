f() {
  local a=1
  for i in x; do
    read -r line
    echo "${a}${i}${line}"
  done
}
