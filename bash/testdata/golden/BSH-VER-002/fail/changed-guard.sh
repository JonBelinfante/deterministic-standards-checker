set -Eeuo pipefail
if (( BASH_VERSINFO[0] < 4 )); then
  exit 1
fi
