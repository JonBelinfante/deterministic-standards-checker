main() {
  while (( $# > 0 )); do
    case "${1}" in
      -h | --help)
        usage
        return 0
        ;;
      --keep-days)
        (( $# >= 2 )) || die 2 '--keep-days needs a value'
        keep="${2}"
        shift 2
        ;;
      --)
        shift
        break
        ;;
      -*)
        die 2 "unknown option: ${1}"
        ;;
      *)
        log WARN x
        ;;
    esac
  done
}
