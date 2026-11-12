f() {
  local -a lines=()
  local output

  output="$(ls)"
  if [[ -n "${output}" ]]; then
    mapfile -t lines <<< "${output}"
  fi
}
