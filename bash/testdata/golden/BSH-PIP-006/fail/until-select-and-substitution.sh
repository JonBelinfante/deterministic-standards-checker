until x; do :; done | y
select x in a; do :; done | c
x=$(a | while read -r l; do :; done)
