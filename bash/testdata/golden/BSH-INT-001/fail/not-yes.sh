# script-kind: executable
# Interactive: true
# Purpose: Ask.

readonly SCRIPT_NAME="${0##*/}"
readonly SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"

source "${SCRIPT_DIR}runtime.sh"
source "${SCRIPT_DIR}interactive.sh"

paint green 'hello'
