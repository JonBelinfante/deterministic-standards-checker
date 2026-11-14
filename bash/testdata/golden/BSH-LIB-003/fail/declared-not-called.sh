# script-kind: library
# Purpose: Text helpers.
# Requires: none
# Depends: other_lib

# Shout a word.
declared_not_called::shout() {
  local word="${1:?word required}"

  printf '%s\n' "${word}"
}
