# Reference text for the canonical block 'start_run_log'. Comments are ignored when a script is compared with it.
# Create this run's log file in RUN_LOG_DIR and say which execution it records.
start_run_log() {
  local stamp
  local cmd
  local final
  local user
  local arg
  local names=''
  local others=0

  for cmd in date id mktemp mv; do
    command -v "${cmd}" > /dev/null || die 1 "missing required command: ${cmd}"
  done
  stamp="$(date -u +%Y%m%dT%H%M%SZ)"
  RUN_LOG="$(mktemp "${RUN_LOG_DIR}/${SCRIPT_NAME}-${stamp}-$$.XXXXXX")"
  final="${RUN_LOG%.*}.log"
  mv -- "${RUN_LOG}" "${final}"
  RUN_LOG="${final}"
  user="$(id -un 2> /dev/null || id -u)"
  log INFO "started ${SCRIPT_NAME} (process $$)"
  log INFO "user ${user} on host ${HOSTNAME}"
  log INFO "directory ${PWD}, script ${0}"
  for arg in "$@"; do
    if [[ "${arg}" == --* ]]; then
      names+=" ${arg%%=*}"
    elif [[ "${arg}" == -?* ]]; then
      names+=" ${arg:0:2}"
    else
      others=$(( others + 1 ))
    fi
  done
  log INFO "options${names:- none} (${others} other arguments)"
}
