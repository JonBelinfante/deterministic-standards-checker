# tools

Repeated work, written once, so it is run instead of being generated each time. The list below is the index: if a task is here, use the script. Each is Python, standard library only, and refuses on anything ambiguous rather than guessing. Run from the repository root.

| Script | Use it to | Example |
|---|---|---|
| [edit_text.py](edit_text.py) | Replace exact text in a file; refuses when the text is missing or appears more than once (`--all` overrides); a JavaScript Object Notation (JSON) batch is all-or-nothing | `python3 tools/edit_text.py README.md "old" "new"` · `python3 tools/edit_text.py FILE --json pairs.json` |
| [t.py](t.py) | Run a flavour's tests and print only the failing tests, their first error line, and the summary; `--coverage` also runs the line and branch gates (not for Bash). The `python` flavour runs on Python 3.12 | `python3 tools/t.py bash` · `python3 tools/t.py docker-compose --coverage` · `python3 tools/t.py python` |
| [ship.py](ship.py) | From a feature branch: commit, push, open or reuse the pull request, wait for its checks, and with `--merge` squash-merge and return to main | `python3 tools/ship.py -m "Title" --all --merge` |
| [ship_release.py](ship_release.py) | Release one flavour from a clean `main`: bump on a branch, merge, `make release`, watch the release workflow, install the plugin. Stops before the tag on any failure. Use it through `make ship-release` in the flavour's folder | `make ship-release VERSION=0.8.2` (in `bash/`) · `python3 tools/ship_release.py --flavour docker --version 0.1.1 --dry-run` |
| [test_drift.py](test_drift.py) | A test, not a tool: fails when the four flavours' copies of their release and build tools drift apart without a recorded reason | `python3 -B -m unittest tools.test_drift` |
| [complexity.py](complexity.py) | Report the cyclomatic complexity (McCabe) of every function in the packages and tools, worst first; `--tighten` lowers the ratchet's baseline after a refactor. The ratchet `test_complexity.py` fails on any new function over 8 or a listed one that got worse | `python3 tools/complexity.py` · `python3 tools/complexity.py --all` · `python3 tools/complexity.py --tighten` |
| [changelog_check.py](changelog_check.py) | AC18 in CI: fail a pull request that changes a flavour's `testdata/golden/` without changing that flavour's `CHANGELOG.md`; `test_changelog_check.py` tests it, and the workflow `changelog-check.yml` runs it | `python3 tools/changelog_check.py --base origin/main` |
| [vendor_covtrace.py](vendor_covtrace.py) | Copy `covtrace` (the coverage tool, in its own repository) from a clean checkout into `vendor/python_code_coverage_check/` and record the repository, commit, version and a SHA-256 per file in `SOURCE`; `test_vendored.py` checks the copy against it with no network | `python3 tools/vendor_covtrace.py ~/sourceCode/python_code_coverage_check` |
| [refactor_check.py](refactor_check.py) | The local gate for a behaviour-preserving refactor: `save` the verdicts on every sample file first, then `check` that they are byte-identical, the suite passes and the changed files' functions are at most 8 | `python3 -B -m tools.refactor_check save bash /tmp/v.json` · `python3 -B -m tools.refactor_check check bash /tmp/v.json bash/bashcheck/rules/cfg.py` |
| [refactor_loop.py](refactor_loop.py) | Drive a behaviour-preserving refactor one file at a time: `next` lists the files with the most excess complexity, `begin` saves the verdict snapshot, `show` lists a file's functions with a hint each, `accept` runs `refactor_check.py` and, on a pass, tightens the baseline and commits the file; on a fail it restores the file and keeps the edit as a patch | `python3 -B -m tools.refactor_loop next` · `python3 -B -m tools.refactor_loop accept bash/bashcheck/rules/cfg.py` |
| [agent_tools/](agent_tools/README.md) | The tools for the agents that build a new flavour. Built so far: `gate` runs a flavour's quality gates, `report_check` holds an agent's final report to its form, `golden_lint` checks a rule's samples, `golden_one` runs one rule's samples, `golden_freeze` proves samples did not change after hand-over, and `rule_skeleton` writes the stubs for a rule. Tests: `python3 -B -m unittest discover -s tools/agent_tools/tests -t .` | `python3 -B -m tools.agent_tools.gate docker-compose test golden` · `python3 -B -m tools.agent_tools.report_check verifier report.json` |

`--merge` and the push inside `ship.py` still go through the permission rules in `.claude/settings.json` (`git push` and `gh pr merge` ask first).

Tests: `python3 -B -m unittest tools.test_tools`

The workflow `tools-test.yml` runs them in continuous integration (CI) when `tools/` changes.

To add a tool, do the task by hand twice. On the third time, write the tool, add a row here and add a test in `test_tools.py`. Anything that depends on one rule or one flavour belongs in that flavour's own `tools/` (`bash/tools/`, `docker-compose/tools/`), not here.
