main() {
  while (( $# > 0 )); do
    case "${1}" in
      -h | --help)
        usage
        return 0
        ;;
      -k | --keep-days)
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
        die 2 "unexpected argument: ${1}"
        ;;
    esac
  done
}
