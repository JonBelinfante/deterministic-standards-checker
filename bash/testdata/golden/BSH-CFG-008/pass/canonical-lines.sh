readonly CONFIG_FILE="${CONFIG_FILE:-}"
[[ -z "${CONFIG_FILE}" ]] || source "${CONFIG_FILE}"
readonly KEEP_DAYS="${KEEP_DAYS:-14}"
