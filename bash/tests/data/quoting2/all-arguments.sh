echo $@
echo "$@"
echo $*
echo "$*"
echo "${@}"
echo ${@}
echo ${*}
echo "${@:2}"
echo ${@:2}
echo "${#@}"
echo ${#@}
for a in $@; do :; done
for a in "$@"; do :; done
x=$@
x="$@"
[[ $@ ]]
f $@ "$@" $*
echo "$(f $@)"
echo "$(f "$@")"
case $@ in a) : ;; esac
cat <<EOF
$@ "$@" $*
EOF
a=($@ "$@")
echo "${a[@]}" ${a[@]} "${a[*]}" ${a[*]}
