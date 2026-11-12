echo a
trap 'on_error "${LINENO}" "${BASH_COMMAND}"' ERR
