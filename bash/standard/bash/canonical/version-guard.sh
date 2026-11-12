# Reference text for the canonical block 'version-guard'. Comments are ignored when a script is compared with it.
if (( BASH_VERSINFO[0] * 100 + BASH_VERSINFO[1] < 404 )); then
  printf '%s requires Bash 4.4 or later\n' "${0##*/}" >&2
  exit 1
fi
