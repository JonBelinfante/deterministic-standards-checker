[[ -n $x ]]
[[ $(f) == a ]]
(( n = $x ))
y=$x
y=$(f)
case $x in $y) : ;; esac
echo $((x + 1))
echo ${#x} $# $? $$ $!
echo ${#x[@]} ${#}
echo $@ $* $0 $1 $-
x=${y:-$z}
local q=$x
export E=$x
readonly R=$(cmd)
declare D=$x
