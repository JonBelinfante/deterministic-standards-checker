declare -n ref=x
echo "${x@Q}" "${#a[@]}" "${a[-1]}"
wait -n
shopt -s lastpipe
