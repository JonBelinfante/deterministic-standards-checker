on_error() {
  local status="${?}"
  local line_no="${1:?line required}"
  local command_text="${2:?command required}"
  local where="${FUNCNAME[1]:-main}"
  log ERROR "failed (status ${status}) at line ${line_no} in ${where}: ${command_text}"
}
trap 'on_error "${LINENO}" "${BASH_COMMAND}"' ERR
