shopt -s nullglob
shopt -u nullglob
shopt -s nullglob
for f in *.log; do
  echo "${f}"
done
