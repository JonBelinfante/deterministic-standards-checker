setup() {
  shopt -s nullglob
}
for f in *.log; do
  echo "${f}"
done
