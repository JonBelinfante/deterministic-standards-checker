set -Eeuo pipefail
if (( BASH_VERSINFO[0] * 100 + BASH_VERSINFO[1] < 500 )); then
  printf '%s requires Bash 5.0 or later\n' "${0##*/}" >&2
  exit 1
fi
shopt -s inherit_errexit
source './common.sh'
readonly B=1
declare RUN_LOG=''
# Print how to run this script.
usage() {
  :
}
trap cleanup EXIT
main "$@"
