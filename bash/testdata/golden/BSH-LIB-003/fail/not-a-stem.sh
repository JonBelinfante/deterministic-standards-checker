# script-kind: library
# Purpose: Text helpers.
# Requires: none
# Depends: Other-Lib

# Shout a word.
not_a_stem::shout() {
  local word="${1:?word required}"

  printf '%s\n' "${word}"
}
