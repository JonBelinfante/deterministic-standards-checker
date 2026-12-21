# Fixers for Python-standard findings

The reference for which tool fixes what, and when to run it. The tools change source files; they judge nothing. The verdict is always the checker's.

## Before you start

- Run from `python/`, with Python 3.12 or later. File names may point anywhere, for example `../docker/dockerfilecheck/cli.py`.
- Work on a clean git tree, so that `git diff` shows every change and `git checkout -- FILE` undoes it.
- `pyfix fix` and `strsplit` need black 25.1.0 on `PATH`. Install the pinned copy once: `make fixer-env`, then `export PATH="$PWD/dist/fixer-bin:$PATH"`.
- `digest` runs `dist/pythoncheck.pyz`: build it with `make py-build`.
- Run each tool as `python3.12 -B -m tools.fixer.NAME ...`. `--help` shows its options.

## Which tool for which finding

| Findings | What you see | Tool | Command |
| --- | --- | --- | --- |
| any | Too much output to read | `digest` | `digest --root DIR --summary FILE...` (file names relative to DIR) |
| STRUCT-009, IMP-002, LAY-005, LAY-006 and other layout | Missing `# python-kind:` line (it adds `test` or `library`: write `script` yourself), relative imports, long lines, wide comments and docstrings | `pyfix fix` | `pyfix fix FILE...` |
| LAY-005 | A string literal that keeps a line over 79 characters | `strsplit` | `strsplit FILE...` |
| NAME-005 | `i`, `x`, `n` and the like | `namemap`, then `pyfix rename` | `namemap map.json FILE...`, read `map.json`, `pyfix rename map.json` |
| NAME-005 (what `namemap` leaves) | No safe suggestion | `pyfix names`, then `pyfix rename` | `pyfix names FILE...`, write the map by hand |
| STRUCT-006, STRUCT-004 | A library with no `__all__`; a test with a `__main__` guard | `tidy` | `tidy FILE...` |
| IDIOM-003 | `os.path.join`, `dirname`, `exists` and the like | `pathconv` | `pathconv FILE...`, then run the tests |
| CLS-007 | A private static method | `statics` | `statics --scope DIR [--base FILE] FILE...` |
| DOC-001 to DOC-008 | Missing docstrings or sections | `docs` | `docs list FILE...`, write the wording, `docs apply text.json` |
| DOC, on rule classes | Many `check` methods that need the same wording | `overrides`, then `docs apply` | `overrides text.json --summary 'Judge the file against {rule}.' FILE...` |

Everything else (complexity, size, security, error handling) needs a person: no tool changes behaviour.

## The order of a mechanical pass

Run in this order, then commit, then fix what is left by hand.

1. `pyfix fix`
2. `pathconv` (tests only), then run the tests
3. `statics`
4. `namemap`, read the map, `pyfix rename`
5. `overrides` (only for rule classes), `docs list`, `docs apply`
6. `tidy` (not on scripts: a script needs no `__all__`)
7. `strsplit`
8. `pyfix fix` again
9. `digest --summary`, then the project's tests

## What each tool will not do

| Tool | Refuses or leaves | What proves the change |
| --- | --- | --- |
| `pyfix fix` | A file whose syntax tree or comment words would differ | The tree comparison |
| `pyfix rename` | A name already used, a keyword, or a result with another tree | The tree comparison |
| `strsplit` | Docstrings, triple quotes, anything that would change the tree | The tree comparison |
| `docs apply` | An entry with a parameter or result not worded, a summary that does not fit, any change beyond docstrings | The tree comparison |
| `statics` | A public name, a name used by another class, file or the base file | The tree comparison |
| `namemap` | A name with no single suggestion, or a parameter some git-tracked file passes by keyword. Run it inside the repository | Read the map before using it |
| `pathconv` | `relpath`, most `abspath`, joins with `""`, `.`, `./x`, `x/` or `//`, calls inside f-strings | **Only your tests** |
| `tidy` | A file that already has `__all__` | **Only your tests** |

`namemap` suggests the names this repository uses, and `overrides` expects classes with `id` or `rule_id` and `check` methods. Both are of little use elsewhere.

## Developing the tools

- They meet the Python standard: `tests/test_own_standard.py` fails on a finding.
- Their tests are in `tests/fixer/`. Line and branch coverage must be 100 per cent: `make py-fixer-branch`, which `make py-release` and the release workflow run.
- The tests that need black skip without it on a developer's machine, and fail in CI.
