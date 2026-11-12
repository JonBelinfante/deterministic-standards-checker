cat < $f
cat <<< $x
cat <<< "$x"
echo a > ${f}
echo a 2>$e
exec 3<$f
cmd >&$fd
while read -r l; do :; done < $f
{ echo a; } > $f
echo > "${f}"
echo a >> $(cmd)
cat < "$f" > "$g" 2> $h
