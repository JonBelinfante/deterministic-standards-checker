# script-kind: library
# Purpose: Text helpers.
# Requires: none

# Shout a word.
own_calls_are_not_dependences::shout() {
  local word="${1:?word required}"

  own_calls_are_not_dependences::shout "${word}"
}
