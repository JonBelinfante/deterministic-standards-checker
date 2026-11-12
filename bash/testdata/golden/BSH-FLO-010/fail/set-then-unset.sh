shopt -s nullglob
shopt -u nullglob
for f in *.log; do
  echo "${f}"
done
