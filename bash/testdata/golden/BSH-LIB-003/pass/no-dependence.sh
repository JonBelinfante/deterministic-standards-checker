# script-kind: library
# Purpose: Text helpers.
# Requires: none

# Shout a word.
no_dependence::shout() {
  local word="${1:?word required}"

  printf '%s\n' "${word}"
}
