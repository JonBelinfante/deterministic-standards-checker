# script-kind: library
# Purpose: Text helpers.
# Requires: none
# Depends: other_lib

# Shout a word.
declared_and_called::shout() {
  local word="${1:?word required}"

  other_lib::upper "${word}"
}
