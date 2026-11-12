x
echo "$?"
if (( $? != 0 )); then :; fi
x || y=$?
