main() {
  case "${1}" in
    --max-size)
      max_size="${2}"
      ;;
  esac
  require_integer max_size "${max_size}"
  (( max_size > 0 ))
}
