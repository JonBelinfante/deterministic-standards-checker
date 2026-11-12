set -Eeuo pipefail
if (( BASH_VERSINFO[0] * 100 + BASH_VERSINFO[1] < 404 )); then
  printf '%s requires Bash 4.4 or later\n' "${0##*/}" >&2
  exit 1
fi
shopt -s inherit_errexit
readonly A="${A:-}"
readonly B=1
declare RUN_LOG=''
# Print how to run this script.
usage() {
  :
}
trap cleanup EXIT
main "$@"
