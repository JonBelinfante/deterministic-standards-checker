# script-kind: library
# Purpose: Text helpers.
# Requires: none

# Shout a word.
call_not_declared::shout() {
  local word="${1:?word required}"

  other_lib::upper "${word}"
}
