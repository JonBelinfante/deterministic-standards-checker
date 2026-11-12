main() {
  local keep_days
  local retry_count
  local wait_seconds
  local db_port
  local max_size
  local rate_limit
  local n_max
  local n_min
  local used_percent

  while (( $# > 0 )); do
    case "${1}" in
      --keep-days)
        keep_days="${2}"
        shift 2
        ;;
      --retry-count)
        retry_count="${2}"
        shift 2
        ;;
      --wait-seconds)
        wait_seconds="${2}"
        shift 2
        ;;
      --db-port)
        db_port="${2}"
        shift 2
        ;;
      --max-size)
        max_size="${2}"
        shift 2
        ;;
      --rate-limit)
        rate_limit="${2}"
        shift 2
        ;;
      --n-max)
        n_max="${2}"
        shift 2
        ;;
      --n-min)
        n_min="${2}"
        shift 2
        ;;
      --used-percent)
        used_percent="${2}"
        shift 2
        ;;
    esac
  done
  sleep "${keep_days}"
  sleep "${retry_count}"
  sleep "${wait_seconds}"
  sleep "${db_port}"
  sleep "${max_size}"
  sleep "${rate_limit}"
  sleep "${n_max}"
  sleep "${n_min}"
  sleep "${used_percent}"
}
