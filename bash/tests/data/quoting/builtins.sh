f() { echo $1; }
trap 'echo $x' EXIT
trap $x EXIT
eval $x
export -f f
unset $x
read -r $x
let n=$x
time $x
local $x
declare -n ref=$x
printf '%s\n' $x
test -n $x
[ -n $x ]
: ${x:=default}
: $(cmd)
