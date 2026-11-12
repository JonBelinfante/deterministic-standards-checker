# Reference text for the canonical block 'trap-err'. Comments are ignored when a script is compared with it.
trap 'on_error "${LINENO}" "${BASH_COMMAND}"' ERR
