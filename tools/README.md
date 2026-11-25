# tools

Repeated work, written once, so it is run instead of being generated each time. The list below is the index: if a task is here, use the script. Each is Python, standard library only, and refuses on anything ambiguous rather than guessing. Run from the repository root.

| Script | Use it to | Example |
|---|---|---|
| [edit_text.py](edit_text.py) | Replace exact text in a file; refuses when the text is missing or appears more than once (`--all` overrides); a JavaScript Object Notation (JSON) batch is all-or-nothing | `python3 tools/edit_text.py README.md "old" "new"` · `python3 tools/edit_text.py FILE --json pairs.json` |
| [t.py](t.py) | Run a flavour's tests and print only the failing tests, their first error line, and the summary; `--coverage` also runs the Compose line and branch gates | `python3 tools/t.py bash` · `python3 tools/t.py docker-compose --coverage` |
| [ship.py](ship.py) | From a feature branch: commit, push, open or reuse the pull request, wait for its checks, and with `--merge` squash-merge and return to main | `python3 tools/ship.py -m "Title" --all --merge` |

`--merge` and the push inside `ship.py` still go through the permission rules in `.claude/settings.json` (`git push` and `gh pr merge` ask first).

Tests: `python3 -B -m unittest tools.test_tools`

The workflow `tools-test.yml` runs them in continuous integration (CI) when `tools/` changes.

To add a tool, do the task by hand twice. On the third time, write the tool, add a row here and add a test in `test_tools.py`. Anything that depends on one rule or one flavour belongs in that flavour's own `tools/` (`bash/tools/`, `docker-compose/tools/`), not here.
