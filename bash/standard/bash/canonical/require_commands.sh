# Reference text for the canonical block 'require_commands'. Comments are ignored when a script is compared with it.
# Fail early if a required command is missing.
require_commands() {
  local cmd

  for cmd in "$@"; do
    command -v "${cmd}" > /dev/null || die 1 "missing required command: ${cmd}"
  done
}
