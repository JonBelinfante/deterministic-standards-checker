echo "${x:-$(cmd $y)}"
echo ${x:-$(cmd $y)}
echo "$(cmd $y)"
echo "$(cmd "$y")"
echo `date`
echo "`date $x`"
diff <(sort $a) <(sort "$b")
echo "${x:-${y:-$z}}"
echo ${x:-${y:-$z}}
echo "$(echo $(echo $z))"
