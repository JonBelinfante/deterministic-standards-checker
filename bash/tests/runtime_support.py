# python-kind: library
"""The script that the tests run with runtime.sh imported or pasted."""
from __future__ import annotations

__all__ = [
    "SCRIPT",
    "runtime_text",
    "pasted",
]

from pathlib import Path

from tests.helpers import TESTDATA


SCRIPT = """#!/usr/bin/env bash
# script-kind: executable
# Purpose: Show what runtime.sh does.
# Usage: shape.sh [-h | --help] MODE
# Requires: cat mkdir
# Exit codes: 0 success, 1 failure, 2 usage or configuration error
set -Eeuo pipefail

shopt -s inherit_errexit

readonly SCRIPT_NAME="${0##*/}"
readonly SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"

source "${SCRIPT_DIR}runtime.sh"

# Print how to run this script.
usage() {
  cat <<'USAGE'
Usage: shape.sh [-h | --help] MODE
USAGE
}

# Fail inside a function.
break_down() {
  log INFO 'about to fail'
  false
}

# Script entry point.
main() {
  local tmp
  local seen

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
        break
        ;;
    esac
  done

  require_commands cat mkdir ${EXTRA_TOOL:-}
  case "${1:-}" in
    normal)
      tmp="$(mktemp -d "${RUN_LOG_DIR}/work.XXXXXX")"
      CLEANUP_PATHS+=("${tmp}")
      mkdir "${tmp}/inside"
      log INFO 'worked'
      printf 'work in %s\\n' "${tmp}"
      ;;
    die)
      die 2 'stop here'
      ;;
    substitution)
      seen="$(die 3 'inside a substitution')"
      printf '%s\\n' "${seen}"
      ;;
    fail)
      break_down
      ;;
    stuck)
      tmp="$(mktemp -d "${RUN_LOG_DIR}/stuck.XXXXXX")"
      mkdir "${tmp}/inner"
      CLEANUP_PATHS+=("${tmp}/inner")
      chmod 555 "${tmp}"
      log INFO 'a path that cannot be removed'
      ;;
    *)
      die 2 "unknown mode: ${1:-}"
      ;;
  esac
}

trap 'on_error "${LINENO}" "${BASH_COMMAND}"' ERR
trap cleanup EXIT

main "$@"
"""


def runtime_text() -> str:
    """Read the text of runtime.sh.

    Returns:
        The text.
    """
    with open(
        str(Path(TESTDATA, "comfort", "runtime.sh")), encoding="utf-8"
    ) as handle:
        return handle.read()


def pasted(script: str) -> str:
    """Paste the text of runtime.sh where the import was.

    The script with the text of runtime.sh where the import was: the
    functions are in the file itself.

    Args:
        script: The script.

    Returns:
        The new script.
    """
    return script.replace(
        'source "${SCRIPT_DIR}runtime.sh"', runtime_text(), 1
    )
