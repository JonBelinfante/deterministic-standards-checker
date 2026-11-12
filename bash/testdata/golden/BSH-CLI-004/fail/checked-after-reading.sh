main() {
  while (( $# > 0 )); do
    case "${1}" in
      -h | --help)
        usage
        return 0
        ;;
      --keep-days)
        keep="${2}"
        (( $# >= 2 )) || die 2 'needs a value'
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
