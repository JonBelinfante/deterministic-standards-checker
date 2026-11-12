#!/usr/bin/env bash
# Awkward but valid constructs. Quotes ' " ` in comments must not matter.
set -Eeuo pipefail
shopt -s extglob nullglob
declare -a arr=(a "b c" 'd' "$(date)" [5]=x)
declare -A map=([k]=v)
readonly X="${X:-$(printf '%s' "a)b")}"
y=$(( (1 + 2) * 3 ))
(( n = y + 1 ))
(( (a + b) * c ))
for (( i = 0; i < 3; i++ )); do echo "${i}"; done
for f in *.log "$@"; do :; done
for x; do :; done
select s in a b; do break; done
while read -r line; do
  echo "${line}"
done < <(printf 'x\n')
until false; do break; done
if [[ "${a}" =~ ^(a|b)+[0-9]$ && ! -f "${b}" || ( -d x ) ]]; then :; fi
if [[ $a == @(x|y) ]]; then :; fi
[[ -n "$(echo "nested $(echo deep)")" ]]
case "${1:-}" in
  -h | --help) echo help ;;
  --) shift ;;
  a*|b?) : ;&
  (c) : ;;&
  *) ;;
esac
f() { echo "$1"; }
function g { echo g; }
function h() { echo h; }
k()
{
  echo k
}
cat <<EOF
body $(date) `uname`
  not a delimiter
EOF
cat <<-'EOT' | tr a b
	tabbed
	EOT
cat <<< "here string"
echo a \
  b \
  c
x=1 y=2 env
a && b || c &
! false
{ echo a; echo b; } > /dev/null 2>&1
( cd /tmp && ls ) | wc -l
echo "${arr[@]}" "${#arr[@]}" "${!arr[@]}" "${x:-${y:-z}}" "${x//a/b}" "${x%%.*}"
echo $'a\tb' "$'no'" 'it'"'"'s'
echo a'b'"c"d\ e
exec 3< /dev/null 4>&-
echo hi 2>&1 >/dev/null
echo ${#} $# $? $$ $! $@ $* $0 $10
trap 'echo "bye"' EXIT
local_var=`echo "plain backtick"`
echo { a , b } {1..3} ~ ~/x
[ -f x ] && test -d y
: ${x:=default}
declare -n ref=arr
printf '%s\n' "line one
line two"
