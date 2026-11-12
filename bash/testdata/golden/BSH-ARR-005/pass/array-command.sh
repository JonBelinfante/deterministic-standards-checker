cmd=(ls -l)
"${cmd[@]}"
env A=1 "${cmd[@]}"
command -v "${x}"
