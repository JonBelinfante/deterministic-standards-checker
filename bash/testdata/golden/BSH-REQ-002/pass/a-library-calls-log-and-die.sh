# script-kind: library
# Purpose: Text helpers.
# Requires: none

# Shout a word.
text_tools::shout() {
  local word="${1:?word required}"

  log INFO "shouting ${word}"
  die 1 'no'
}
