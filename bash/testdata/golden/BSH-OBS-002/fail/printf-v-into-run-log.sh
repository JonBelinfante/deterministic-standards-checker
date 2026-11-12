declare RUN_LOG=''
f() {
  printf -v RUN_LOG '%s' x
}
