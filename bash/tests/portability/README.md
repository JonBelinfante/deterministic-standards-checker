# Portability tests

`run-corpus.sh` runs every script in `testdata/comfort/` and checks exit codes and key output: the normal path, every error path, the failure trace, run logs, cleanup, and the configuration file route (33 checks).

Run it on each supported platform with that platform's own tools. Results (12 November 2026, 33 checks; the first three were 27 checks on 6 November before `whole-script-proof.sh` was added):

| Platform | Bash | Result |
|---|---|---|
| macOS 27.0.1 (arm64), system tools only | 5.3.20 (Homebrew) | 33 passed |
| Alpine (Docker, aarch64, BusyBox, musl) | 5.2.37 | 33 passed |
| Alpine (Docker, aarch64, BusyBox, musl) | 4.4.23, the baseline | 33 passed |
| Linux with GNU tools (Debian 13, glibc 2.41, Docker, aarch64) | 5.2.37 | 33 passed |
| Windows, Git Bash | | not run. Accepted by Jon Belinfante on 12 November 2026 as covered by reasoning: it cannot be reached from the machines used so far |

```
W=/tmp/corpus-work D=$PWD/testdata/comfort bash tests/portability/run-corpus.sh
```
