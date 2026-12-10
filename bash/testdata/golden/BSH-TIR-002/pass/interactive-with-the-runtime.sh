# script-kind: executable
# Interactive: yes
# Purpose: x

readonly SCRIPT_NAME="${0##*/}"
readonly SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"

source "${SCRIPT_DIR}runtime.sh"

# Print how to run this script.
usage() {
  :
}

# Script entry point.
main() {
  :
}
