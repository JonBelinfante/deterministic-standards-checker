main() {
  local n_max

  case "${1}" in
    --n-max)
      n_max="${2}"
      ;;
  esac
  echo $(( n_max + 1 ))
}
