detect_platform() {
  echo linux
}
if [[ "$(detect_platform)" == linux ]]; then
  :
fi
