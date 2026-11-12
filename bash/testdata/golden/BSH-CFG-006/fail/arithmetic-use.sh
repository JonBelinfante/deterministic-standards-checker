main() {
  case "${1}" in
    --max-size)
      max_size="${2}"
      ;;
  esac
  (( max_size > 0 ))
}
