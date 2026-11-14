# script-kind: library
# Purpose: Text helpers.
# Requires: none
# Depends: 

# Shout a word.
empty_line::shout() {
  local word="${1:?word required}"

  printf '%s\n' "${word}"
}
