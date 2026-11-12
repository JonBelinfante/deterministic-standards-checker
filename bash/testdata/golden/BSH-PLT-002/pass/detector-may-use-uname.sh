detect_platform() {
  case "$(uname -s)" in
    Linux)
      printf "%s\n" linux
      ;;
  esac
}
