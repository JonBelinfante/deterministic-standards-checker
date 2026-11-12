f() {
  declare -nr x=y
  typeset -n x=y
  local -rn x=y
  readonly -n x=y
}
