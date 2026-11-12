for f in $(ls); do :; done
for f in "$(ls)"; do :; done
for f in `ls`; do :; done
select f in $(ls); do break; done
for f in a $(b) c; do :; done
for f in "$@"; do :; done
for f; do :; done
for ((i=0;i<3;i++)); do :; done
