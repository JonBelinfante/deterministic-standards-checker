detect_platform() {
  case "${OSTYPE}" in
    linux*)
      printf '%s\n' linux
      ;;
    *)
      printf '%s\n' unknown
      ;;
  esac
}
