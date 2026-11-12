if ! grep -q x f; then
  echo none
fi
cmd || die 1 failed
