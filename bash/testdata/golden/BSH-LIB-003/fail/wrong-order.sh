# script-kind: library
# Purpose: Text helpers.
# Requires: none
# Depends: beta_lib alpha_lib

# Shout a word.
wrong_order::shout() {
  local word="${1:?word required}"

  alpha_lib::first "${word}"
  beta_lib::second "${word}"
}
