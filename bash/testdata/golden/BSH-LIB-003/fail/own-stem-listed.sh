# script-kind: library
# Purpose: Text helpers.
# Requires: none
# Depends: own_stem_listed

# Shout a word.
own_stem_listed::shout() {
  local word="${1:?word required}"

  own_stem_listed::shout "${word}"
}
