cat <<EOF
$x $(cmd $y)
EOF
cat <<'EOF'
$x
EOF
cat <<EOF | foo $z
body
EOF
cat <<-EOF
	$a
	EOF
