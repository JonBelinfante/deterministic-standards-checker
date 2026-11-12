while IFS= read -r l; do
  echo "${l}"
done < file
while IFS= read -r l; do
  echo "${l}"
done <<< "${out}"
