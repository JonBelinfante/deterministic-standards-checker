echo $x ${x} "$x" "${x}"
echo $_ ${_} "$_"
echo $1 ${1} $@ $* $# $? $$ $! $0 $-
echo $x_y $x1 $_x $X
echo $((x + $y + ${z}))
(( n = $a + ${b} + c ))
[[ $x == ${y} ]]
case $x in $y) : ;; esac
echo "pre$x post${y}"
echo ${x:-$y} ${x:-${y}}
read -r $v
unset $v
local y=$x
x=$y
cat <<EOF
$x ${y}
EOF
echo `echo $x`
echo $(echo $x)
