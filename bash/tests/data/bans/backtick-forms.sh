echo `date`
echo "`date`"
x=`date`
cat <<EOF
`date`
EOF
[[ `date` == a ]]
case `x` in a) : ;; esac
for i in `ls`; do :; done
a=(`x`)
echo $(( `date` ))
(( n = `date` ))
echo $(echo `date`)
