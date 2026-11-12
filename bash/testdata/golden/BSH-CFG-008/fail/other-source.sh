readonly CONFIG_FILE="${CONFIG_FILE:-}"
[[ -z "${CONFIG_FILE}" ]] || source "${CONFIG_FILE}"
source ./helpers.sh
