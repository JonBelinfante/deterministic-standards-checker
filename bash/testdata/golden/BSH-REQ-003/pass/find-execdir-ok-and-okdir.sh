# Requires: find mv rm touch
find . -execdir rm {} +
find . -ok mv {} x ";"
find . -okdir touch {} ";"
