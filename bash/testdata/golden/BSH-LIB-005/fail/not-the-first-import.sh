readonly SCRIPT_NAME="${0##*/}"
readonly SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"
readonly LIB_DIR="${LIB_DIR:-}"

source "${SCRIPT_DIR}other/text-tools.sh"
source "${SCRIPT_DIR}runtime.sh"
