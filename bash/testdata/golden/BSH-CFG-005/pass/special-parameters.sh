f() {
  echo "${1}" "$@" "$#" "${FUNCNAME[0]}" "${LINENO}"
}
