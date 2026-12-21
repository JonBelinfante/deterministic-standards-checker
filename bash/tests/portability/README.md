# Portability tests

`run-corpus.sh` runs every script in `testdata/comfort/` and checks exit codes and key output: the normal path, every error path, the failure trace, run logs, cleanup, and the configuration file route (33 checks).

The harness imports the standard's runtime library. So `runtime.sh` (a copy of `testdata/comfort/runtime.sh`) sits beside it in this folder. Keep the two together when you copy the harness to another machine.

Run it on each supported platform with that platform's own tools. Results (12 November 2026 unless a row says otherwise, 33 checks; the first three were 27 checks on 6 November before `whole-script-proof.sh` was added):

| Platform | Bash | Result |
| --- | --- | --- |
| macOS 27.0.1 (arm64), system tools only | 5.3.20 (Homebrew) | 33 passed |
| Alpine (Docker, aarch64, BusyBox, musl) | 5.2.37 | 33 passed |
| Alpine (Docker, aarch64, BusyBox, musl) | 4.4.23, the baseline until decision 020 (13 November 2026) moved it to 5.0 | 33 passed |
| Linux with GNU tools (Debian 13, glibc 2.41, Docker, aarch64) | 5.2.37 | 33 passed |
| macOS 27.0.1 (arm64), system tools only (14 November 2026, standard version 4) | 5.3.20 (Homebrew) | 33 passed |
| Bash 5.0, the baseline (Docker `bash:5.0`, aarch64, BusyBox; 14 November 2026) | 5.0.18 | 33 passed |
| Linux with GNU tools (Debian 13, Docker, aarch64; 14 November 2026) | 5.2.37 | 33 passed |
| Alpine 3.24 (Docker, aarch64, BusyBox, musl; 14 November 2026) | 5.3.9 | 33 passed |
| macOS 27.0.1 (arm64), system tools only (14 November 2026, standard version 6, `runtime.sh`) | 5.3.20 (Homebrew) | 33 passed |
| Bash 5.0, the baseline (Docker `bash:5.0`; 14 November 2026, standard version 6, `runtime.sh`) | 5.0.18 | 33 passed |
| Linux with GNU tools (Debian 13, Docker, aarch64; 14 November 2026, standard version 6, `runtime.sh`) | 5.2.37 | 33 passed |
| Alpine 3.24 (Docker, aarch64, BusyBox, musl; 14 November 2026, standard version 6, `runtime.sh`) | 5.3.9 | 33 passed |
| macOS 27.0.1 (arm64), system tools only (15 November 2026, standard version 7, run log) | 5.3.20 (Homebrew) | 33 passed |
| Bash 5.0, the baseline (Docker `bash:5.0`; 15 November 2026, standard version 7, run log) | 5.0.18 | 33 passed |
| Linux with GNU tools (Debian 13, Docker, aarch64; 15 November 2026, standard version 7, run log) | 5.2.37 | 33 passed |
| Alpine 3.24 (Docker, aarch64, BusyBox, musl; 15 November 2026, standard version 7, run log) | 5.3.9 | 33 passed |
| Windows, Git Bash | | not run. Accepted by Jon Belinfante on 12 November 2026 as covered by reasoning: it cannot be reached from the machines used so far. |

**Signals and the log file (15 November 2026, decision 024).** The 33 checks start and end the run log of every medium and large script, with `id`, `mv` and `mktemp` on each platform's own tools (BusyBox on Alpine). They do not send signals, because signals behave differently by platform. A short script was therefore also run on each of the four platforms above. It imports `runtime.sh`, is started in the background with `--demo value`, and is sent SIGTERM and then (in a second run) SIGHUP once it says it is ready. On all four platforms, SIGTERM gave exit 143 and SIGHUP gave exit 129. The log's last lines were `ERROR interrupted by SIGNAME` and `finished with status 143` (or 129). The log was named `sig.sh-UTCSTAMP-PID.log`. No work folder was left behind, and the option value `value` appeared nowhere in the log. SIGINT is not sent from a background job, because a shell starts those with SIGINT ignored. Bash cannot trap an ignored signal. `tests/test_runtime_signals.py` covers SIGINT with real signals on the machines that run the suite.

```bash
WORK_DIR=/tmp/corpus-work CORPUS_DIR=$PWD/testdata/comfort bash tests/portability/run-corpus.sh
```

`WORK_DIR` (an empty directory, deleted and recreated) and `CORPUS_DIR` are required; `RUN_LOG_DIR` is optional. `--help` prints the usage.

## The harness is itself written to the Bash standard

`run-corpus.sh` was converted on 12 November 2026, so it meets all 163 rules (it had 354 findings before). It is a large script: it carries the full template, and its cases are run by small functions instead of top-level commands. What changed for a user:

- The environment variables are `WORK_DIR` and `CORPUS_DIR` (they were `W` and `D`; the standard forbids single-letter names).
- The first line of output names the machine as Bash describes it (for example `aarch64-apple-darwin27.0.0`), instead of `uname` output.
- It keeps going when a check fails, counts every failure and then exits 1, as before. It also writes its own run log to `RUN_LOG_DIR`.

The 33 checks, their labels and their order are unchanged. On macOS (Bash 5.3.20) the output of the converted harness is identical to the original's, apart from the platform line, for a passing run and for a run where every check fails. **The table above was produced by the original harness. After the conversion it has been run on macOS only; the Debian and Alpine runs (including Bash 4.4) are still to be repeated.**
