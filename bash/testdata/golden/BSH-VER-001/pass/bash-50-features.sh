declare -n ref=x
echo "${x@Q}" "${#a[@]}" "${a[-1]}"
wait -n
shopt -s lastpipe
now="${EPOCHSECONDS}"
echo "${EPOCHREALTIME}" "${BASH_ARGV0}"
wait -f "${pid}"
shopt -s localvar_inherit localvar_unset progcomp_alias assoc_expand_once
