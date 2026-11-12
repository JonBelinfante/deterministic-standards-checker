trap cleanup EXIT
trap 'on_error "${LINENO}" "${BASH_COMMAND}"' ERR
