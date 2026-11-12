get_value() {
  eval "${text}"
}

show_config() {
  source "${file}"
}

read_environment() {
  . "${file}"
}
