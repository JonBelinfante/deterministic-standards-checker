f() {
  if true; then
    cat <<EOF
body at column one
  and indented
EOF
      echo after
  fi
}
