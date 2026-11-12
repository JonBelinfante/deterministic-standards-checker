main() {
  case "${1}" in
    --max-count)
      max_count="${2}"
      ;;
  esac
  [[ "${max_count}" =~ ${INTEGER_PATTERN} ]] || die 2 x
  seq "${max_count}"
}
