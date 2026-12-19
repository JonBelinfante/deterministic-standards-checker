# Repository decision 004. One coverage tool, kept in its own repository and vendored

Status: **agreed by Jon, 28 November 2026** ("start step 1 on a feature branch", "Do 2 - I have repository python_code_coverage_check").

## Decision

1. **One tool measures coverage for all three flavours.** It is `covtrace`, in the repository <https://github.com/JonBelinfante/python_code_coverage_check> (Apache 2.0, standard library only, Python 3.9 or later). It replaces `tools/coverage.py`, `tools/branch.py` and, for Bash, `tools/traced.py` in each flavour, which had become three copies that differed.
2. **This repository keeps a pinned copy, not a dependency.** The folder `covtrace/` is vendored in `vendor/python_code_coverage_check/`, and the file `SOURCE` beside it names the repository, the commit, the version and the SHA-256 of every file. `tools/test_vendored.py` checks the copy against it with no network, and `tools-test.yml` runs it. To change the tool, change it in its repository, commit there, and run `python3 tools/vendor_covtrace.py PATH_TO_CHECKOUT`. This keeps the rule that nothing is installed and every dependency is pinned.
3. **The tool knows no flavour.** It takes the package, the tests folder and the options on the command line. What only Bash needs is Bash's own: `bash/tools/covhook.py` raises the file time limit (Bash decision 015) while the suite is traced, and is passed as `--hook`; the Bash line count leaves out abstract bodies (`--exclude-abstract`); the table of seconds per test class, which balances the workers, is `bash/tools/class_seconds.json`.
4. **One traced run gives lines and arcs.** `make py-branch` reports both in every flavour; `make py-coverage` is lines only. Compose and Dockerfile no longer run the suite twice in `py-release`, in `docker-compose-test.yml`, `dockerfile-test.yml` and the two release workflows. Bash keeps four workers (`JOBS=1` for one); Compose and Dockerfile run in one process, which takes about six seconds.
5. **The figures must not move.** The tool was proved on the same code: Bash 3,021 arcs and 8,073 lines, Compose 855 and 2,604, Dockerfile 601 and 2,134, all at 100 per cent.
6. **This replaces a copy, so it is written down.** Repository decision 002 keeps the release tools as copies and tests that they stay level. The coverage tool is the exception because it is the same code in every flavour and is not part of any flavour's product.

## Not done

A Claude plugin that runs the tool is a later step. The repository has no release tag yet, so the pin is a commit (`SOURCE`), not a version. It is pinned at `c4256ff`, which counts the arcs of `try`/`else`/`finally`, loop `else` and `async` code; the figures of all three flavours were the same before and after.
