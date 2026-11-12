x=$(a && b || c)
if a && b || c; then :; fi
[[ x ]] && y || z
a && { b; } || c
