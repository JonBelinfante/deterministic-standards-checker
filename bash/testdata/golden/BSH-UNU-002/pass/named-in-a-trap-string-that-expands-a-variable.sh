# Handle it.
handle_it() {
  :
}

# Install it.
install_it() {
  local name

  trap "handle_it ${name}" INT
}

install_it
