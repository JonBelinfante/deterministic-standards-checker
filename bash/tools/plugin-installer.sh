#!/usr/bin/env bash
# script-kind: executable
# Purpose: Build the Claude plugin, add its marketplace, install it, then check it is installed.
# Usage: plugin-installer.sh [-h | --help]
# Requires: cat claude make python3
# Exit codes: 0 success, 1 failure, 2 usage or configuration error
set -Eeuo pipefail

if (( BASH_VERSINFO[0] * 100 + BASH_VERSINFO[1] < 500 )); then
  printf '%s requires Bash 5.0 or later\n' "${0##*/}" >&2
  exit 1
fi

shopt -s inherit_errexit

# Environment: all values are optional.
# MARKETPLACE_ROOT is the folder the marketplace is built under (default: HOME).
# RUN_LOG_DIR defaults to the temporary directory.
readonly MARKETPLACE_ROOT="${MARKETPLACE_ROOT:-${HOME}}"

readonly SCRIPT_NAME="${0##*/}"
readonly SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"
readonly MARKETPLACE_DIR="${MARKETPLACE_ROOT}/.claude/local-marketplaces/bashcheck"
readonly MARKETPLACE_NAME='bashcheck'
readonly PLUGIN_ID='bash-standard@bashcheck'
readonly PLUGIN_MANIFEST='plugin/.claude-plugin/plugin.json'
readonly SAMPLE_ROOT='testdata/comfort'
readonly SAMPLE_SCRIPT='testdata/comfort/hello.sh'

source "${SCRIPT_DIR}runtime.sh"

# Print how to run this script.
usage() {
  cat <<'USAGE'
Usage: plugin-installer.sh [-h | --help]

Build the Claude plugin into a local marketplace folder, add that marketplace to Claude
Code, install the plugin from it, and then check the result. Run it from the bash/ folder.
The claude command must be on your PATH.

Steps:
  1. make plugin-install: build the plugin and the marketplace into that folder
  2. claude plugin marketplace add (or update, if it is already added)
  3. claude plugin install bash-standard@bashcheck (an installed copy is replaced)
  4. run the installed check.py on a reference script: it must report that it conforms
  5. claude plugin list: the plugin must be listed and enabled

Environment:
  MARKETPLACE_ROOT  folder to build under (default: HOME); the marketplace goes in
                    MARKETPLACE_ROOT/.claude/local-marketplaces/bashcheck
  RUN_LOG_DIR      directory for this run's log file (default: temporary directory)

Then run /reload-plugins in any Claude Code session that is already open.
Exit codes: 0 success, 1 failure, 2 usage or configuration error
USAGE
}

# Fail early if this is not the bash/ folder of the repository.
check_location() {
  log INFO 'checking that this is the bash/ folder'
  [[ -f "${PLUGIN_MANIFEST}" ]] || die 2 'run this from the bash/ folder of the repository'
}

# Print what a command printed when it listed the installed plugins, as JSON.
list_plugins() {
  claude plugin list --json
}

# Print what is in the listing after the entry for the plugin, or nothing when it is not listed.
entry_of_plugin() {
  local listing="${1:?listing required}"
  local marker="\"id\": \"${PLUGIN_ID}\""

  if [[ "${listing}" == *"${marker}"* ]]; then
    printf '%s\n' "${listing#*"${marker}"}"
  fi
}

# Print the folder the installed copy of the plugin is in.
find_install_path() {
  local entry
  local rest

  entry="$(entry_of_plugin "$(list_plugins)")"
  [[ -n "${entry}" ]] || die 1 "${PLUGIN_ID} is not in the plugin list"
  rest="${entry#*\"installPath\": \"}"
  printf '%s\n' "${rest%%\"*}"
}

# Build the plugin and its marketplace into MARKETPLACE_DIR.
build_marketplace() {
  log INFO 'building the plugin and its marketplace'
  make plugin-install PLUGIN_DIR="${MARKETPLACE_DIR}"
}

# Add the marketplace to Claude Code, or refresh it when it is already added.
add_marketplace() {
  local known

  log INFO 'adding the marketplace'
  known="$(claude plugin marketplace list --json)"
  if [[ "${known}" == *"\"name\": \"${MARKETPLACE_NAME}\""* ]]; then
    claude plugin marketplace update "${MARKETPLACE_NAME}"
  else
    claude plugin marketplace add "${MARKETPLACE_DIR}"
  fi
}

# Install the plugin from the marketplace, replacing a copy that is already installed.
install_from_marketplace() {
  local entry

  log INFO 'installing the plugin from the marketplace'
  entry="$(entry_of_plugin "$(list_plugins)")"
  if [[ -n "${entry}" ]]; then
    claude plugin uninstall "${PLUGIN_ID}" --keep-data
  fi
  claude plugin install "${PLUGIN_ID}"
}

# Run the installed check.py on a reference script: it must say the script conforms.
run_installed_check() {
  local install_path
  local result

  log INFO 'running the installed check.py on a reference script'
  install_path="$(find_install_path)"
  if ! result="$(python3 -B "${install_path}/bin/check.py" --plan --root "${SAMPLE_ROOT}" \
    "${SAMPLE_SCRIPT}")"; then
    die 1 "the installed check.py did not accept ${SAMPLE_SCRIPT}: ${result}"
  fi
  if [[ "${result}" != *'conforms to the Bash standard'* ]]; then
    die 1 "unexpected output from check.py: ${result}"
  fi
  printf 'check.py in %s: %s\n' "${install_path}" "${result%%.*}."
}

# Confirm that claude plugin list shows the plugin, enabled.
confirm_listed() {
  local entry

  log INFO 'confirming the plugin is listed and enabled'
  entry="$(entry_of_plugin "$(list_plugins)")"
  [[ -n "${entry}" ]] || die 1 "${PLUGIN_ID} is not in claude plugin list"
  if [[ "${entry%%\"installPath\"*}" != *'"enabled": true'* ]]; then
    die 1 "${PLUGIN_ID} is listed but not enabled"
  fi
  printf 'claude plugin list: %s is installed and enabled\n' "${PLUGIN_ID}"
}

# Script entry point.
main() {
  start_run_log "$@"

  while (( $# > 0 )); do
    case "${1}" in
      -h | --help)
        usage
        return 0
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
  require_commands cat claude make python3
  check_location
  build_marketplace
  add_marketplace
  install_from_marketplace
  run_installed_check
  confirm_listed
  printf 'Done. Run /reload-plugins in any Claude Code session that is already open.\n'
}

trap 'on_error "${LINENO}" "${BASH_COMMAND}"' ERR
trap cleanup EXIT

trap_signals

main "$@"
