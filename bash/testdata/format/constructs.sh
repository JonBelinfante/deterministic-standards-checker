# Constructs written the way the standard describes them. The printer must leave
# every line of this file unchanged.
shopt -s nullglob

declare -a LIST=(alpha beta gamma)
declare -a LONG=(
  first-element
  second-element
  third-element
)

wait_for() {
  local name="${1:?name required}"

  while IFS= read -r line; do
    printf '%s\n' "${line}"
  done < "${name}"

  for item in "${LIST[@]}"; do
    case "${item}" in
      alpha | beta)
        printf 'ab\n'
        ;;
      -*)
        die 2 "unknown: ${item}"
        ;;
      *)
        printf 'other\n'
        ;;
    esac
  done

  if [[ -n "${name}" && -f "${name}" ]]; then
    printf 'yes\n'
  elif [[ -d "${name}" ]]; then
    printf 'dir\n'
  else
    printf 'no\n'
  fi

  (( count += 1 ))
  total=$(( count * 2 ))
  printf '%s\n' "${total}" > /dev/null 2>&1
}

pipeline() {
  find . -name '*.log' -print |
    sort |
    uniq -c |
    head -n 3

  command_one "${1}" &&
    command_two "${1}" ||
    die 1 'failed'

  cat <<'TEXT'
  indented text is data
TEXT

  (
    cd "${1}"
    ls
  )

  {
    printf 'a\n'
    printf 'b\n'
  } > "${2}"

  mycmd \
    --first "${1}" \
    --second "${2}"
}

until [[ -f ready ]]; do
  sleep 1
done
