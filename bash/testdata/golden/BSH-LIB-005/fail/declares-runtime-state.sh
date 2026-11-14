readonly SCRIPT_NAME="${0##*/}"
readonly SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"

source "${SCRIPT_DIR}runtime.sh"
readonly RUN_LOG_DIR="${RUN_LOG_DIR:-/tmp}"
