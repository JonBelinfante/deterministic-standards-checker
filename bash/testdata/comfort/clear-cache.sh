#!/usr/bin/env bash
# script-kind: executable
# Interactive: yes
# Purpose: Delete the files in a cache directory after asking for confirmation.
# Usage: clear-cache.sh [-h | --help] [--yes] [--dir DIR]
# Requires: cat find
# Exit codes: 0 success, 1 failure, 2 usage or configuration error
set -Eeuo pipefail

if (( BASH_VERSINFO[0] * 100 + BASH_VERSINFO[1] < 500 )); then
  printf '%s requires Bash 5.0 or later\n' "${0##*/}" >&2
  exit 1
fi

shopt -s inherit_errexit

readonly SCRIPT_NAME="${0##*/}"
readonly SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"

source "${SCRIPT_DIR}runtime.sh"
source "${SCRIPT_DIR}interactive.sh"

# Print how to run this script.
usage() {
  cat <<'USAGE'
Usage: clear-cache.sh [-h | --help] [--yes] [--dir DIR]

Delete the files directly inside a cache directory. Ask first, unless --yes is given.

Options:
  --yes      do not ask; assume the answer is yes (required without a terminal)
  --dir DIR  the cache directory (default: asked for)

Exit codes: 0 success, 1 failure, 2 usage or configuration error
USAGE
}

# Ask for the directory when none was given, confirm, then delete the files in it.
clear_files() {
  local assume_yes="${1:?assume required}"
  local dir="${2:-}"

  if [[ -z "${dir}" ]]; then
    dir="$(ask 'Cache directory' '/var/tmp/cache')"
  fi
  [[ -d "${dir}" ]] || die 2 "not a directory: ${dir}"

  if confirm "${assume_yes}" "Delete the files in ${dir}?"; then
    find "${dir}" -mindepth 1 -maxdepth 1 -type f -delete
    log INFO "cleared ${dir}"
    paint green 'Cache cleared.'
  else
    paint yellow 'Nothing deleted.'
  fi
}

# Script entry point.
main() {
  local assume_yes=0
  local dir=''

  start_run_log "$@"

  while (( $# > 0 )); do
    case "${1}" in
      -h | --help)
        usage
        return 0
        ;;
      --yes)
        assume_yes=1
        shift
        ;;
      --dir)
        (( $# >= 2 )) || die 2 '--dir needs a value'
        dir="${2}"
        shift 2
        ;;
      --)
        shift
        break
        ;;
      -*)
        die 2 "unknown option: ${1} (try --help)"
        ;;
      *)
        die 2 "unexpected argument: ${1} (try --help)"
        ;;
    esac
  done

  (( $# == 0 )) || die 2 "unexpected argument: ${1} (try --help)"
  require_commands find
  clear_files "${assume_yes}" "${dir}"
}

trap 'on_error "${LINENO}" "${BASH_COMMAND}"' ERR
trap cleanup EXIT

trap_signals

main "$@"
