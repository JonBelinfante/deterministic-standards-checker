# script-kind: executable
# Interactive: yes
# Purpose: Ask.

readonly SCRIPT_NAME="${0##*/}"
readonly SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"

source "${SCRIPT_DIR}runtime.sh"
source "${SCRIPT_DIR}interactive.sh"

main() {
  local assume_yes=0

  case "${1:-}" in
    --yes)
      assume_yes=1
      ;;
    *)
      :
      ;;
  esac
  confirm "${assume_yes}" 'Go?'
}
