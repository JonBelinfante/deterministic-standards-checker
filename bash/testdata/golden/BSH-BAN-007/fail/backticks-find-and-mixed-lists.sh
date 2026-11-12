for f in `ls`; do :; done
for f in $(find . -name x); do :; done
for f in "$(ls)" $(ls); do :; done
