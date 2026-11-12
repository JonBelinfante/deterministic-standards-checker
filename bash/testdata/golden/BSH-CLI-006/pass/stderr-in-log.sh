log() {
  printf x >&2
}
if (( BASH_VERSINFO[0] < 4 )); then
  printf y >&2
fi
echo out
