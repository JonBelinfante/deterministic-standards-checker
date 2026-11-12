echo "${!x}"
echo "${!arr[@]}"
echo "${!prefix*}"
echo "${!prefix@}"
echo "${!x:-d}"
declare -n r=x
local -n r
declare -rn r
typeset -n t
readonly -n q
declare -a x
local -A m
echo "${x}"
echo "${#x}"
echo ${!1}
