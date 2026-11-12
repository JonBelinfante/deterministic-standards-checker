readonly PATTERN='^[0-9]+$'
readonly -r OTHER='x'
readonly
LOCAL='y'
[[ $v =~ ${PATTERN} ]]
[[ $v =~ $PATTERN ]]
[[ $v =~ "${PATTERN}" ]]
[[ $v =~ ^[0-9]+$ ]]
[[ $v =~ ${LOCAL} ]]
[[ $v =~ ${OTHER} ]]
[[ $v =~ ${PATTERN}x ]]
[[ $v =~ ${PATTERN:-x} ]]
[[ $v =~ ${UNKNOWN} ]]
[[ $v == a && $w =~ ${PATTERN} ]]
[[ ( $v =~ ^a$ ) ]]
if [[ $v =~ ${PATTERN} ]]; then :; fi
f() {
  [[ $v =~ ${PATTERN} ]]
  readonly INNER='z'
  [[ $v =~ ${INNER} ]]
}
