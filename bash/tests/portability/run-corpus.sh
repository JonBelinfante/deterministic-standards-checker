#!/usr/bin/env bash
# Portability test for the comfort corpus. It is a test harness, not a corpus script, so it does not follow the Bash standard.
# Usage: W=<empty work dir> D=<path to testdata/comfort> bash tests/portability/run-corpus.sh
# Run it on each platform. Use only the platform's own tools on PATH. Needs Bash 4.4 or later on PATH as `bash`.
# Runs the comfort corpus and checks exit codes and key output. Needs W (work dir) and D (corpus dir).
set -u
pass=0
fail=0
check() {
  local label="$1" want_exit="$2" want_text="$3" got_exit="$4" got_out="$5"
  if [[ "${got_exit}" == "${want_exit}" && "${got_out}" == *"${want_text}"* ]]; then
    pass=$((pass + 1)); printf 'PASS  %-58s exit=%s\n' "${label}" "${got_exit}"
  else
    fail=$((fail + 1)); printf 'FAIL  %-58s exit=%s (wanted %s, text %q)\n      %s\n' "${label}" "${got_exit}" "${want_exit}" "${want_text}" "${got_out}"
  fi
}
run() { # label want_exit want_text -- command...
  local label="$1" we="$2" wt="$3"; shift 4
  local out; out="$("$@" 2>&1)"; check "${label}" "${we}" "${wt}" "$?" "${out}"
}
echo "== $(uname -s) $(uname -m) | bash ${BASH_VERSION} | $(command -v find) $(command -v sort)"
rm -rf "${W}"; mkdir -p "${W}/logs" "${W}/runlogs" "${W}/small" "${W}/docs"
head -c 2000 /dev/zero | tr '\0' x > "${W}/logs/new.log"
head -c 5000 /dev/zero | tr '\0' x > "${W}/logs/big.log"
echo old > "${W}/logs/old.log"; touch -t 202001010000 "${W}/logs/old.log"
printf 'a\nb\nc\n' > "${W}/docs/one.txt"; printf 'x\n' > "${W}/docs/two.txt"
printf 'LOG_DIR="${LOG_DIR:-%s/logs}"\nREPORT_FILE="${REPORT_FILE:-%s/report-from-config.txt}"\nKEEP_DAYS="${KEEP_DAYS:-30}"\n' "${W}" "${W}" > "${W}/app.conf"

echo "-- hello.sh (small)"
run "default"                 0 "Hello, world." -- env RUN_LOG_DIR="${W}/small" bash "${D}/hello.sh"
run "positional name"         0 "Hello, Ada."   -- env RUN_LOG_DIR="${W}/small" bash "${D}/hello.sh" Ada
run "--help"                  0 "Usage: hello.sh" -- env RUN_LOG_DIR="${W}/small" bash "${D}/hello.sh" --help
run "unknown option"          2 "unknown option" -- env RUN_LOG_DIR="${W}/small" bash "${D}/hello.sh" --bogus
n="$(grep -c '' "${W}/small/hello.sh.log")"
check "single appended log has 3 lines (help logs nothing)" 0 "3" 0 "${n// /}"

echo "-- count-lines.sh (medium)"
run "counts lines"            0 "total"          -- env RUN_LOG_DIR="${W}/runlogs" TARGET_DIR="${W}/docs" bash "${D}/count-lines.sh"
run "TARGET_DIR missing"      2 "TARGET_DIR must be set" -- env RUN_LOG_DIR="${W}/runlogs" bash "${D}/count-lines.sh"
run "failure is traced"       1 "failed (status" -- env RUN_LOG_DIR="${W}/runlogs" TARGET_DIR="${W}/nope" bash "${D}/count-lines.sh"
run "help with no environment" 0 "Usage: count-lines.sh" -- env -i PATH="${PATH}" bash "${D}/count-lines.sh" --help

echo "-- disk-check.sh (medium)"
run "under the limit"         0 "percent full." -- env RUN_LOG_DIR="${W}/runlogs" CHECK_PATH=/ bash "${D}/disk-check.sh" --max-percent 100
run "over the limit"          1 "limit is 0"    -- env RUN_LOG_DIR="${W}/runlogs" CHECK_PATH=/ bash "${D}/disk-check.sh" --max-percent 0
run "bad number"              2 "whole number"  -- env RUN_LOG_DIR="${W}/runlogs" CHECK_PATH=/ bash "${D}/disk-check.sh" --max-percent abc
run "CHECK_PATH missing"      2 "CHECK_PATH must be set" -- env RUN_LOG_DIR="${W}/runlogs" bash "${D}/disk-check.sh"
run "option needs a value"    2 "needs a value" -- env RUN_LOG_DIR="${W}/runlogs" CHECK_PATH=/ bash "${D}/disk-check.sh" --max-percent

echo "-- rotate-logs.sh (reference)"
run "help with no environment" 0 "Usage: rotate-logs.sh" -- env -i PATH="${PATH}" bash "${D}/rotate-logs.sh" --help
run "LOG_DIR missing"         2 "LOG_DIR must be set" -- env -i PATH="${PATH}" RUN_LOG_DIR="${W}/runlogs" bash "${D}/rotate-logs.sh"
run "bad option"              2 "unknown option" -- env -i PATH="${PATH}" RUN_LOG_DIR="${W}/runlogs" bash "${D}/rotate-logs.sh" --nope
run "bad value"               2 "whole number"  -- env -i PATH="${PATH}" RUN_LOG_DIR="${W}/runlogs" LOG_DIR="${W}/logs" REPORT_FILE="${W}/r0.txt" bash "${D}/rotate-logs.sh" --keep-days abc
run "normal run compresses 1" 0 "Compressing 1 log." -- env -i PATH="${PATH}" RUN_LOG_DIR="${W}/runlogs" LOG_DIR="${W}/logs" REPORT_FILE="${W}/report.txt" bash "${D}/rotate-logs.sh"
check "old.log was compressed" 0 "old.log.gz" 0 "$(ls "${W}/logs")"
check "report lists the largest logs" 0 "big.log" 0 "$(cat "${W}/report.txt")"
run "failure is traced"       1 "in compress_old" -- env -i PATH="${PATH}" RUN_LOG_DIR="${W}/runlogs" LOG_DIR="${W}/nope" REPORT_FILE="${W}/r1.txt" bash "${D}/rotate-logs.sh"
run "config file supplies values" 0 "Nothing to compress" -- env -i PATH="${PATH}" RUN_LOG_DIR="${W}/runlogs" CONFIG_FILE="${W}/app.conf" bash "${D}/rotate-logs.sh"
check "report came from the config value" 0 "report-from-config.txt" 0 "$(ls "${W}")"
run "environment wins over config" 0 "Nothing to compress" -- env -i PATH="${PATH}" RUN_LOG_DIR="${W}/runlogs" CONFIG_FILE="${W}/app.conf" REPORT_FILE="${W}/report-from-env.txt" bash "${D}/rotate-logs.sh"
check "report came from the environment value" 0 "report-from-env.txt" 0 "$(ls "${W}")"
echo "-- whole-script-proof.sh (large)"
run "help with no environment" 0 "Usage: whole-script-proof.sh" -- env -i PATH="${PATH}" bash "${D}/whole-script-proof.sh" --help
run "SCAN_DIR missing"        2 "SCAN_DIR must be set" -- env -i PATH="${PATH}" RUN_LOG_DIR="${W}/runlogs" bash "${D}/whole-script-proof.sh"
run "bad value"               2 "whole number"  -- env -i PATH="${PATH}" RUN_LOG_DIR="${W}/runlogs" SCAN_DIR="${W}/docs" REPORT_FILE="${W}/proof-r0.txt" bash "${D}/whole-script-proof.sh" --top abc
run "not a directory"         2 "not a directory" -- env -i PATH="${PATH}" RUN_LOG_DIR="${W}/runlogs" SCAN_DIR="${W}/nope" REPORT_FILE="${W}/proof-r1.txt" bash "${D}/whole-script-proof.sh"
run "totals lines by type"    0 "txt 4"         -- env -i PATH="${PATH}" RUN_LOG_DIR="${W}/runlogs" SCAN_DIR="${W}/docs" REPORT_FILE="${W}/proof-report.txt" bash "${D}/whole-script-proof.sh"
check "report lists the largest file" 0 "one.txt" 0 "$(cat "${W}/proof-report.txt")"
check "no leftover temporary files" 0 "OK" 0 "$([[ -z "$(ls "${W}" | grep -E '\.[A-Za-z0-9]{6}$' || true)" ]] && echo OK || echo LEFTOVER)"
logs="$(ls "${W}/runlogs" | wc -l | tr -d ' ')"
echo "-- run log files written (medium and large): ${logs}"
echo "== ${pass} passed, ${fail} failed"
[[ "${fail}" -eq 0 ]]
