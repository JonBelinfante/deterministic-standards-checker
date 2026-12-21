# 013: The single-file build, and the Linux and second-Python proof

<!-- toc -->

- [Decision](#decision)
- [Evidence (11 November 2026)](#evidence-11-november-2026)
- [Update, 12 November 2026](#update-12-november-2026)
- [Not covered](#not-covered)

<!-- tocstop -->

Date: 11 November 2026. Gates G4 and G5 of the replacement gate (design section 7). Accepted by Jon Belinfante.

## Decision

- The deliverable is `dist/bashcheck.pyz` with `dist/bashcheck.pyz.sha256` beside it, built by `make py-build`
  (`tools/build_zipapp.py`, standard library only). Run it as `python3 bashcheck.pyz check --root DIR FILE...`.
- The rule catalogue moved into the package (`bashcheck/data/rules.json`) so the file carries the rules (constraint 3).
  The loader reads it with `pkgutil.get_data`, which works from the source tree and from the zip.
- To make the bytes reproducible, the build sorts entries by name, sets every timestamp to 1 January 1980 and stores no
  compression. No compression means no zlib version can change the output. The build also leaves out `__pycache__`,
  sets the first line to `#!/usr/bin/env python3` and fixes the permissions.
  `tests/test_build.py` builds twice and compares the bytes. It checks the checksum file, the entry order, the dates
  and the cache-free contents. It also checks that the file's output equals the source tree's output on the comfort
  scripts.

## Evidence (11 November 2026)

| Where | Python | Suite | Build twice |
| --- | --- | --- | --- |
| macOS (this machine) | 3.9.6 | all pass | identical |
| Linux, Docker `python:3.9-slim` | 3.9.25 | 1,042 tests pass (3 skipped: no shfmt) | identical |
| Linux, Docker `python:3.13-slim` | 3.13.18 | 1,042 tests pass (3 skipped) | identical |

All five builds give the Secure Hash Algorithm 256 (SHA-256) checksum `e5d0fd2f838a7db5f771bae7698c0eae8579fa21894675fbf309ad4d8c716158`. The proof then ran the file on all 1,110
`.sh` files under `testdata/` on macOS (3.9.6) and on Linux (3.9 and 3.13): the output (8,752,425 bytes) is
byte-identical on all three. The checksum above is for that source state; it changes whenever the package changes.

## Update, 12 November 2026

The same proof was repeated on the current source (1,050 tests, 1,179 clauses). Each run also checked the verdict on all 1,672 `.sh` files under `testdata/` and `tests/data/` against the macOS 3.9.6 run, and built the single file.

| Where | Python | Suite | Verdict on 1,672 files | `bashcheck.pyz` SHA-256 |
| --- | --- | --- | --- | --- |
| macOS (this machine) | 3.9.6 | all pass | reference | `d880f3a482b6...` |
| macOS (this machine) | 3.14.10 | all pass | not compared | `d880f3a482b6...` |
| Linux, Docker `python:3.9-slim` | 3.9.25 | all pass (3 skipped: no shfmt) | identical | identical |
| Linux, Docker `python:3.10-slim` | 3.10.22 | all pass (3 skipped) | identical | identical |
| Linux, Docker `python:3.11-slim` | 3.11.18 | all pass (3 skipped) | identical | identical |
| Linux, Docker `python:3.12-slim` | 3.12.16 | all pass (3 skipped) | identical | identical |
| Linux, Docker `python:3.13-slim` | 3.13.18 | all pass (3 skipped) | identical | identical |

The portability corpus (33 checks, including the large script `whole-script-proof.sh`) also passes on macOS, Debian 13 with GNU tools, Alpine and the Bash 4.4 baseline (see `tests/portability/README.md`). The checksum is that of the source at this date and changes with the package.

New tests, `tests/test_every_rule_input.py`, run one passing and one failing golden sample for every rule through the safety guards (nothing started, no network, only the declared files and the rule data opened, nothing written) and through four encoding changes: carriage return and line feed (CRLF) endings, a byte order mark, no final newline and invalid bytes in Unicode Transformation Format 8-bit (UTF-8). Before, only a few hand-made scripts met those guards.

## Not covered

Windows and Git Bash (the platform the PLT rules concern) have not been run: they cannot be reached from the macOS and Linux machines used so far. The checksum must be re-recorded at each release.
