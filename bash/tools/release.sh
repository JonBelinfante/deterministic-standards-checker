#!/usr/bin/env bash
# script-kind: executable
# Purpose: Check, build, tag and publish a release: the checker, its plugin and the release pack.
# Usage: release.sh [-h | --help] [--dry-run] --tag TAG
# Requires: cat cut date gh git grep id make mktemp mv python3 rm tar
# Exit codes: 0 success, 1 failure, 2 usage or configuration error
set -Eeuo pipefail

if (( BASH_VERSINFO[0] * 100 + BASH_VERSINFO[1] < 500 )); then
  printf '%s requires Bash 5.0 or later\n' "${0##*/}" >&2
  exit 1
fi

shopt -s inherit_errexit
export LC_COLLATE=C

# Environment: all values are optional.
# RELEASE_BRANCH is the branch a release is made from (default main).
# RELEASE_REMOTE is the git remote that receives the tag (default origin).
# INSTALL_PLUGIN set to yes also installs the built plugin into HOME (default no).
# RUN_LOG_DIR defaults to the temporary directory.
readonly RELEASE_BRANCH="${RELEASE_BRANCH:-main}"
readonly RELEASE_REMOTE="${RELEASE_REMOTE:-origin}"
readonly INSTALL_PLUGIN="${INSTALL_PLUGIN:-no}"
readonly RUN_LOG_DIR="${RUN_LOG_DIR:-${TMPDIR:-/tmp}}"

readonly SCRIPT_NAME="${0##*/}"
readonly TAG_PATTERN='^v[0-9]+\.[0-9]+\.[0-9]+$'
readonly VERSION_PATTERN='[0-9]+\.[0-9]+\.[0-9]+'
readonly CHECKER_VERSION_FILE='bashcheck/version.py'
readonly PLUGIN_MANIFEST='plugin/.claude-plugin/plugin.json'
declare RUN_LOG=''
declare -a CLEANUP_PATHS=()

# Append a line to the run log and, for WARN and ERROR, to standard error.
log() {
  local level="${1:?level required}"
  local message="${2:?message required}"
  local now="${EPOCHREALTIME}"
  local fraction="${now#*[.,]}"
  local stamp
  local line

  TZ=UTC printf -v stamp '%(%Y-%m-%dT%H:%M:%S)T' "${now%%[.,]*}"
  line="${stamp}.${fraction:0:3}Z ${level} ${message}"
  if [[ -n "${RUN_LOG}" ]]; then
    printf '%s\n' "${line}" >> "${RUN_LOG}"
  fi
  if [[ "${level}" != 'INFO' ]]; then
    printf '%s: %s\n' "${SCRIPT_NAME}" "${line}" >&2
  fi
}

# Log an error, then exit with the given status.
die() {
  local status="${1:?status required}"
  local message="${2:?message required}"

  log ERROR "${message}"
  exit "${status}"
}

# Log where a command failed: its line, the function it was in, and the command itself.
on_error() {
  local status="${?}"
  local line_no="${1:?line required}"
  local command_text="${2:?command required}"
  local where="${FUNCNAME[1]:-main}"

  log ERROR "failed (status ${status}) at line ${line_no} in ${where}: ${command_text}"
}

# Print how to run this script.
usage() {
  cat <<'USAGE'
Usage: release.sh [-h | --help] [--dry-run] --tag TAG

Check, build, tag and publish a release. Run it from the bash/ folder, on the release
branch, with everything committed and pushed.

  --tag TAG   v and the version, for example v1.2.3 (required). The version must equal
              VERSION in bashcheck/version.py and every other place that states it
              (tools/bump_version.py raises them together; run it first).
  --dry-run   do every check, test and build, but do not tag, push or create the release

Steps: check the tag and git state, run the tests, build the checker and the plugin, pack
the plugin and the release pack, push an annotated tag, create the GitHub Release.

Environment:
  RELEASE_BRANCH  branch a release is made from (default: main)
  RELEASE_REMOTE  git remote that receives the tag (default: origin)
  INSTALL_PLUGIN  yes also installs the built plugin into HOME (default: no)
  RUN_LOG_DIR     directory for this run's log file (default: temporary directory)

Exit codes: 0 success, 1 failure, 2 usage or configuration error
USAGE
}

# Fail early if a required command is missing.
require_commands() {
  local cmd

  for cmd in "$@"; do
    command -v "${cmd}" > /dev/null || die 1 "missing required command: ${cmd}"
  done
}

# Create this run's log file in RUN_LOG_DIR and say which execution it records.
start_run_log() {
  local stamp
  local cmd
  local final
  local user
  local arg
  local names=''
  local others=0

  for cmd in date id mktemp mv; do
    command -v "${cmd}" > /dev/null || die 1 "missing required command: ${cmd}"
  done
  stamp="$(date -u +%Y%m%dT%H%M%SZ)"
  RUN_LOG="$(mktemp "${RUN_LOG_DIR}/${SCRIPT_NAME}-${stamp}-$$.XXXXXX")"
  final="${RUN_LOG%.*}.log"
  mv -- "${RUN_LOG}" "${final}"
  RUN_LOG="${final}"
  user="$(id -un 2> /dev/null || id -u)"
  log INFO "started ${SCRIPT_NAME} (process $$)"
  log INFO "user ${user} on host ${HOSTNAME}"
  log INFO "directory ${PWD}, script ${0}"
  for arg in "$@"; do
    if [[ "${arg}" == --* ]]; then
      names+=" ${arg%%=*}"
    elif [[ "${arg}" == -?* ]]; then
      names+=" ${arg:0:2}"
    else
      others=$(( others + 1 ))
    fi
  done
  log INFO "options${names:- none} (${others} other arguments)"
}

# Remove the temporary paths of the run, write the last log line, and say where the log is.
end_run_log() {
  local status="${1:?status required}"

  if (( ${#CLEANUP_PATHS[@]} > 0 )); then
    if ! rm -rf -- "${CLEANUP_PATHS[@]:?no paths to remove}"; then
      log WARN 'some temporary paths could not be removed'
    fi
  fi
  if [[ -n "${RUN_LOG}" ]]; then
    log INFO "finished with status ${status} after ${SECONDS} seconds"
    printf 'log: %s\n' "${RUN_LOG}" >&2
  fi
}

# Record how the run ended: the EXIT handler.
cleanup() {
  local status="${?}"

  end_run_log "${status}"
}

# Handle a signal that ends the run: say which one, then stop with the status a shell gives it.
on_signal() {
  local name="${1:?signal name required}"
  local number

  number="$(kill -l "${name}")"
  die "$(( 128 + number ))" "interrupted by SIG${name}"
}

# Install the traps for the signals that end a run (INT, TERM, HUP); call it after the two traps.
trap_signals() {
  local name

  for name in INT TERM HUP; do
    trap "on_signal ${name}" "${name}"
  done
}

# Fail early if the tag is not v followed by a three-part version.
check_tag_format() {
  local tag="${1:?tag required}"

  log INFO "checking the tag ${tag}"
  if [[ ! "${tag}" =~ ${TAG_PATTERN} ]]; then
    die 2 "the tag must be v and a version such as v1.2.3, got: ${tag}"
  fi
}

# Print the first version number found on the first line of a file that contains a key.
version_in_file() {
  local path="${1:?path required}"
  local key="${2:?key required}"
  local line

  line="$(grep -m 1 -- "${key}" "${path}")"
  printf '%s\n' "${line}" | grep -E -o -m 1 -- "${VERSION_PATTERN}"
}

# Fail early if the tag, the checker's version and the plugin's version are not the same.
check_versions() {
  local tag="${1:?tag required}"
  local wanted="${tag#v}"
  local checker
  local plugin

  log INFO "checking that the versions say ${wanted}"
  if ! python3 -B -m tools.bump_version --check > /dev/null; then
    die 1 'the places that state the version disagree (see tools/bump_version.py --check)'
  fi
  checker="$(version_in_file "${CHECKER_VERSION_FILE}" '^VERSION')"
  plugin="$(version_in_file "${PLUGIN_MANIFEST}" '"version"')"
  if [[ "${checker}" != "${wanted}" ]]; then
    die 1 "${CHECKER_VERSION_FILE} says ${checker}, not ${wanted}"
  fi
  if [[ "${plugin}" != "${wanted}" ]]; then
    die 1 "${PLUGIN_MANIFEST} says ${plugin}, not ${wanted}"
  fi
}

# Fail early unless the release branch is checked out, clean, pushed and free of the tag.
check_git_state() {
  local tag="${1:?tag required}"
  local branch
  local pending
  local remote_tags

  log INFO "checking the git state on ${RELEASE_BRANCH}"
  branch="$(git rev-parse --abbrev-ref HEAD)"
  [[ "${branch}" == "${RELEASE_BRANCH}" ]] || die 1 "on branch ${branch}, not ${RELEASE_BRANCH}"
  pending="$(git status --porcelain)"
  [[ -z "${pending}" ]] || die 1 'there are uncommitted changes'
  git fetch --quiet "${RELEASE_REMOTE}"
  if [[ "$(git rev-parse HEAD)" != "$(git rev-parse "${RELEASE_REMOTE}/${RELEASE_BRANCH}")" ]]; then
    die 1 "HEAD is not the same as ${RELEASE_REMOTE}/${RELEASE_BRANCH}: push or pull first"
  fi
  if git rev-parse --quiet --verify "refs/tags/${tag}" > /dev/null; then
    die 1 "the tag ${tag} already exists here"
  fi
  remote_tags="$(git ls-remote --tags "${RELEASE_REMOTE}" "refs/tags/${tag}")"
  [[ -z "${remote_tags}" ]] || die 1 "the tag ${tag} already exists on ${RELEASE_REMOTE}"
}

# Run the whole test suite and check that the reference scripts have no findings.
run_tests() {
  log INFO 'running the tests'
  make py-test
  log INFO 'checking the reference scripts'
  make py-run
}

# Build the checker and the plugin, and pack the plugin into the given archive.
build_release() {
  local version="${1:?version required}"
  local archive="${2:?archive required}"

  log INFO "building the checker and the plugin for ${version}"
  make py-build
  make plugin-build
  tar -czf "${archive}" -C dist/plugin .
  log INFO 'building the release pack'
  python3 -B -m tools.release_pack --version "${version}" --out dist
}

# Create the annotated tag, push it, and create the GitHub Release with its files.
publish_release() {
  local tag="${1:?tag required}"
  local archive="${2:?archive required}"
  local digest

  digest="$(cut -d ' ' -f 1 dist/bashcheck.pyz.sha256)"
  log INFO "tagging ${tag} (bashcheck.pyz SHA-256 ${digest})"
  git tag -a "${tag}" -m "Bash checker ${tag#v}"
  git push "${RELEASE_REMOTE}" "${tag}"
  gh release create "${tag}" \
    --title "${tag#v}" \
    --notes "bashcheck.pyz SHA-256: ${digest}" \
    dist/bashcheck.pyz \
    dist/bashcheck.pyz.sha256 \
    "${archive}" \
    "dist/release-pack-${tag#v}.md" \
    "dist/comfort-trail-${tag#v}.jsonl"
}

# Install the built plugin into the local marketplace folder under HOME.
install_plugin() {
  log INFO 'installing the plugin into HOME'
  make plugin-install
}

# Do every step for one tag. With dry_run set to yes, stop before tagging.
release() {
  local tag="${1:?tag required}"
  local dry_run="${2:?dry run required}"
  local archive="dist/bash-standard-plugin-${tag#v}.tar.gz"

  log INFO 'starting the release steps'
  check_tag_format "${tag}"
  [[ -f "${CHECKER_VERSION_FILE}" ]] || die 2 'run this from the bash/ folder'
  check_versions "${tag}"
  check_git_state "${tag}"
  run_tests
  build_release "${tag#v}" "${archive}"
  if [[ "${dry_run}" == 'no' ]]; then
    publish_release "${tag}" "${archive}"
  else
    log INFO "dry run: ${tag} not tagged, pushed or published"
  fi
  if [[ "${INSTALL_PLUGIN}" == 'yes' ]]; then
    install_plugin
  fi
}

# Script entry point.
main() {
  local tag=''
  local dry_run='no'

  start_run_log "$@"

  while (( $# > 0 )); do
    case "${1}" in
      -h | --help)
        usage
        return 0
        ;;
      --tag)
        (( $# >= 2 )) || die 2 '--tag needs a value'
        tag="${2}"
        shift 2
        ;;
      --dry-run)
        dry_run='yes'
        shift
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
  require_commands cat cut date gh git grep id make mktemp mv python3 rm tar
  [[ -n "${tag}" ]] || die 2 '--tag is required (try --help)'
  release "${tag}" "${dry_run}"
}

trap 'on_error "${LINENO}" "${BASH_COMMAND}"' ERR
trap cleanup EXIT

trap_signals

main "$@"
