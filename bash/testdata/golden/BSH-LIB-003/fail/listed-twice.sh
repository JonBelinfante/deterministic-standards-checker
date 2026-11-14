# script-kind: library
# Purpose: Text helpers.
# Requires: none
# Depends: other_lib other_lib

# Shout a word.
listed_twice::shout() {
  local word="${1:?word required}"

  other_lib::upper "${word}"
}
