if [[ -n "${STRICT:-}" ]]; then
  shopt -s nullglob
fi
for f in *.log; do
  echo "${f}"
done
