now_stamp() {
  local now="${EPOCHREALTIME}"
  printf '%s %s\n' "${now}" "${EPOCHSECONDS}"
}
