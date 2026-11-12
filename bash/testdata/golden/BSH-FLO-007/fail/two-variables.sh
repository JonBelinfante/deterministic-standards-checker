while IFS= read -r a b; do
  echo "${a}"
done < file
