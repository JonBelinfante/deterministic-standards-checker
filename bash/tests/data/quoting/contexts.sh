f() {
  local y=$1
  if [[ $y == a ]]; then
    echo $y
  elif (( $y > 1 )); then
    printf '%s\n' "$y" $z
  fi
  case $y in
    a) echo ${y} ;;
    *) echo "${y}" ;;
  esac
  for i in $y; do echo $i; done
  while read -r l; do echo $l; done < $y
  x=$(echo $y)
  echo "$(echo $y)" $(echo "$y")
}
