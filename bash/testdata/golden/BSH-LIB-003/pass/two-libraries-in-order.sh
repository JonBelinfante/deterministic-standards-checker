# script-kind: library
# Purpose: Text helpers.
# Requires: none
# Depends: alpha_lib beta_lib

# Shout a word.
two_libraries_in_order::shout() {
  local word="${1:?word required}"

  alpha_lib::first "${word}"
  beta_lib::second "${word}"
}
