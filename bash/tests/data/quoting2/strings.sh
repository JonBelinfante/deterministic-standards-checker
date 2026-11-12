echo "plain"
echo 'plain'
echo ""
echo ''
echo "has 'single'"
echo "esc \$x"
echo "esc \`x"
echo "esc \"x\""
echo "esc \\x"
echo "other \n"
echo "with $x"
echo "with ${x}"
echo "with $(f)"
echo "with `f`"
echo "with $((1+2))"
echo "a" 'b' "c d"
x="plain"
x='plain'
x=("a" 'b')
[[ -n "a" ]]
[[ $x == "lit" ]]
case x in "a") : ;; esac
echo ${x:-"d"}
echo ${x:-'d'}
echo $'ansi'
echo "$'x"
cat <<'E'
"quoted" 'text'
E
cat <<E
"quoted" 'text'
E
echo "nested $(echo "inner")"
echo "a
b"
