f() {
  {
    echo a
      echo b
  } > out
  true && {
    echo c
  }
  while read -r l; do
  echo "${l}"
  done < <(printf 'x\n')
}
