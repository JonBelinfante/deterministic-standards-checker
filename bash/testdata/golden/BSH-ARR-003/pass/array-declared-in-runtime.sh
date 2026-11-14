readonly SCRIPT_NAME="${0##*/}"
readonly SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"

source "${SCRIPT_DIR}runtime.sh"

f() {
  local tmp

  tmp="$(mktemp "${x}.XXXXXX")"
  CLEANUP_PATHS+=("${tmp}")
}
