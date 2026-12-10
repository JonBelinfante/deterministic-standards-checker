# Reference text for the canonical block 'interactive'. Comments are not compared.
# script-kind: library
# Purpose: The standard's interactive functions: ask, confirm and paint.
# Requires: none

# Environment: TERM defaults to dumb, which paint treats as a terminal without colour.
readonly TERM="${TERM:-dumb}"

# Stop with status 2 when there is no terminal to ask on.
require_terminal() {
  local message="${1:?message required}"

  if ! : 2> /dev/null < /dev/tty; then
    die 2 "no terminal to ask: ${message} (use --yes)"
  fi
}

# Ask a question on the terminal and print the answer, or the default when it is blank.
ask() {
  local message="${1:?message required}"
  local default="${2:?default required}"
  local answer=''

  require_terminal "${message}"
  printf '%s [%s] ' "${message}" "${default}" > /dev/tty
  read -r answer < /dev/tty || answer=''
  printf '%s\n' "${answer:-${default}}"
}

# Ask a yes or no question: return 0 for yes and 1 for no (the first argument 1 says yes unasked).
confirm() {
  local assume="${1:?assume required}"
  local message="${2:?message required}"
  local answer=''

  if [[ "${assume}" == '1' ]]; then
    return 0
  fi
  require_terminal "${message}"
  printf '%s [y/N] ' "${message}" > /dev/tty
  read -r answer < /dev/tty || answer=''
  case "${answer}" in
    y | Y | yes | YES | Yes)
      return 0
      ;;
    *)
      return 1
      ;;
  esac
}

# Print a line of text in a colour, but only on a terminal that wants colour.
paint() {
  local colour="${1:?colour required}"
  local text="${2:?text required}"
  local code

  case "${colour}" in
    red)
      code='31'
      ;;
    green)
      code='32'
      ;;
    yellow)
      code='33'
      ;;
    bold)
      code='1'
      ;;
    *)
      die 2 "unknown colour: ${colour}"
      ;;
  esac
  if [[ -t 1 && ! -v NO_COLOR && "${TERM}" != 'dumb' ]]; then
    printf '\033[%sm%s\033[0m\n' "${code}" "${text}"
  else
    printf '%s\n' "${text}"
  fi
}
