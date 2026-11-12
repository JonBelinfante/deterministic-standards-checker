set -o nullglob
for f in *.log; do
  echo "${f}"
done
