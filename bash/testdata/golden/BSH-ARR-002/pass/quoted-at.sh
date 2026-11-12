a=(x y)
for i in "${a[@]}"; do
  echo "${i}" "${a[0]}" "${#a[@]}" "${!a[@]}"
done
