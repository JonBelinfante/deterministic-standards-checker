# script-kind: executable
# Interactive: yes
# Purpose: Ask.

readonly SCRIPT_NAME="${0##*/}"
readonly SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"

source "${SCRIPT_DIR}runtime.sh"
source "${SCRIPT_DIR}interactive.sh"

while IFS= read -r line; do
  printf '%s\n' "${line}"
done < "${file}"
