detect_platform() {
  case "${OSTYPE}" in
    linux*)
      echo linux
      ;;
  esac
}
case "$(detect_platform)" in
  linux)
    :
    ;;
esac
