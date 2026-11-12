for i in $x; do :; done
for i in "${x[@]}"; do :; done
for i in $(seq 3); do :; done
for ((i = 0; i < $n; i++)); do :; done
select s in $list; do break; done
for i; do :; done
for i in a $b "$c" ${d}; do :; done
