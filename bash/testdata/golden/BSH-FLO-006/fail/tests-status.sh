grep -q x f
if [[ $? -eq 0 ]]; then
  echo found
fi
