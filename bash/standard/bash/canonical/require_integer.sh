# Reference text for the canonical block 'require_integer'. Comments are ignored when a script is compared with it.
# Fail early if a value is not a whole number.
require_integer() {
  local name="${1:?name required}"
  local value="${2:?value required}"

  if [[ ! "${value}" =~ ${INTEGER_PATTERN} ]]; then
    die 2 "${name} must be a whole number, got: ${value}"
  fi
}
