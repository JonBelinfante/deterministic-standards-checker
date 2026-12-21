# Python checker

<!-- toc -->

- [Use](#use)
- [Develop](#develop)
- [Add a rule](#add-a-rule)
- [Tools each test needs](#tools-each-test-needs)
- [Where things are](#where-things-are)

<!-- tocstop -->

Checks a Python file against the Python standard (`docs/python-standard.md`). It never runs the file, never imports it and never
judges whether it works. Pass or fail only: there is no warning tier. The checker meets its own standard: its code, its tools and
its tests are judged by the rules they define (`tests/test_own_standard.py`, an empty baseline).

## Use

Python 3.12 or later. No other tool is needed at run time.

**Download** the single file and its checksum. Set `v` to the version you want, from the
[Releases page](https://github.com/JonBelinfante/deterministic-standards-checker/releases) (tags `python-vX.Y.Z`):

```bash
v=X.Y.Z   # put the version here, for example 1.2.3
base=https://github.com/JonBelinfante/deterministic-standards-checker/releases/download/python-v$v
curl -fLO "$base/pythoncheck.pyz" -O "$base/pythoncheck.pyz.sha256"
shasum -a 256 -c pythoncheck.pyz.sha256
```

On Linux, `sha256sum -c` does the same as `shasum -a 256 -c`. If your `python3` is older than 3.12, write `python3.12` in the
commands below. Version 1.0.0 stops there with an `ImportError` and exit code 1; later versions say so and exit 3.

**Where the file is.** There are two ways to get it, and the commands below say `pythoncheck.pyz` for either:

- **Downloaded:** in the folder where you ran `curl`.
- **Built from a clone of this repository:** `make py-build`, run in `python/`, writes `python/dist/pythoncheck.pyz`. The
  `dist/` folder is not in git, so a fresh clone does not have it until you build.

From any other folder, give the full path, for example `python3 -I /path/to/deterministic-standards-checker/python/dist/pythoncheck.pyz`.

**Run it:**

```bash
python3 -I pythoncheck.pyz check --root DIR FILE...
python3 -I pythoncheck.pyz check --root DIR --format json FILE...
python3 -I pythoncheck.pyz rules
python3 -I pythoncheck.pyz explain RE-001
python3 -I pythoncheck.pyz version
```

- `--root` is the directory that the file names are relative to. Each file is judged on its own; a file outside the root is an error.
  The caller names the files: the checker never guesses which files are Python.
- A file name is read relative to `--root`, not to the folder you are in: with `--root src`, write `a.py`, not `src/a.py`.
- The checker does not search folders: a folder name is an input error. To check a folder and its subfolders, run this from
  its top (give the path to `pythoncheck.pyz`):

  ```bash
  find . -name '*.py' -not -path '*/.venv/*' -print0 | xargs -0 python3 -I pythoncheck.pyz check --root .
  ```
- A file declares its profile in a header comment, `# python-kind: script`, `library` or `test`. A file with no declaration is
  judged by the rules that apply to every profile.
- No option names a rule or a limit. Nothing inside a file switches a rule off.
- A file that does not parse fails STRUCT-001 and nothing else is judged on it.

Exit codes: 0 conforms, 1 does not conform, 2 usage or input error, 3 the checker did not run (an internal fault or the 5-second
limit per file). Exit 3 gives no verdict.

A finding names the line, the column and the rule, and never prints a value back: a secret in a file does not reach a terminal, a
continuous integration (CI) log or a model.

`make py-build` builds the single file `dist/pythoncheck.pyz`, with its checksum in `dist/pythoncheck.pyz.sha256`. The same source
gives the same bytes.

Build the Claude plugin `python-standard` with `make plugin-build` into `dist/plugin/`, and install it with `make plugin-install`. It has two
skills: `python-standard` for writing to the standard, and `python-check` for checking and fixing. The wrapper `bin/check.py` verifies
`pythoncheck.pyz` against its checksum and a digest written at build time, and then runs the checker, passing its output on unchanged. If a run has not finished after 120 seconds, the wrapper gives no verdict and exits 3. The wrapper starts on Python 3.9 or later; where `python3` is older than 3.12 it runs the checker with `python3.12`, `python3.13` or `python3.14` from PATH, and with none it exits 3. It
accepts `--plan`, `--hook` and `--verify SHA256`. An optional hook, switched on with `PYTHONCHECK_HOOK=1`, checks a written `.py` file.

## Develop

**Fixing findings:** the tools in [tools/fixer/](tools/fixer/README.md) make the mechanical fixes. Their README says which to run for which finding.

Run from this folder. Use Python 3.12, the baseline; CI also runs 3.13 and 3.14, on Ubuntu and macOS.

| Command | What it does |
| --- | --- |
| `make py-test` | every test |
| `make py-test-log` | every test, named, output kept in `logs/` (not in git) |
| `make py-coverage` | Line coverage of the package must be 100 per cent (stdlib only; the vendored `covtrace`). |
| `make py-branch` | Line and branch coverage must both be 100 per cent, from one traced run in four worker processes (`JOBS=1` for one). |
| `make py-fixer-branch` | Line and branch coverage of `tools/fixer` must be 100 per cent (needs black). |
| `make fixer-env` | Install the pinned black, for the fixers and their tests, into `dist/fixer-env/`. |
| `make py-complexity` | No function may be over a complexity of 8. |
| `make py-run` | The reference files (`testdata/comfort/`) must report no findings. |
| `make py-docs` | regenerate the rule tables of the standard from `pythoncheck/data/rules.json` (the standard must not change) |
| `make py-import FAMILY="RE SEC"` | copy a family or a rule from the standard into `rules.json` |
| `make py-clauses` | regenerate `testdata/golden/PYT-*/clauses.txt` from `tools/clauses/` |
| `make py-snapshot` | record the verdict on the reference files (read the diff before committing it) |
| `make py-corpus` | run the checker on the corpus and record what each file breaks (read the diff) |
| `make py-build` | build `dist/pythoncheck.pyz` and its checksum |
| `make release-check` | The file is reproducible and runs alone with the interpreter on the reference files. |
| `make bump VERSION=X.Y.Z` | raise the version everywhere, roll the CHANGELOG, write `docs/releases/X.Y.Z.md` |
| `make versions` | say whether every place that states the version agrees |
| `make release TAG=python-vX.Y.Z [DRY=--dry-run]` | check, test, build, tag and publish a release |
| `make ship-release VERSION=X.Y.Z` | the whole release in one command (`docs/releasing.md`) |
| `make plugin-build` | build `dist/plugin/`, the Claude plugin with the checker built in |
| `make plugin-install` | install the plugin into Claude Code and verify it (needs `claude` on PATH) |
| `make py-release` | the whole test pyramid, in order, as the release gate |

The layout is in `docs/design/python-checker-solution-design.md`. The parser is `pythoncheck/syntax/`. The facts that the rules
share are in modules such as `names.py`, `nodes.py`, `imports.py`, `scopes.py`, `regex.py` and `sensitive.py`; `tests/test_architecture.py`
says what may import what. The rules are one class each in `pythoncheck/rules/`. The rule text, reason and fix live in
`pythoncheck/data/rules.json`, not in the code.

## Add a rule

A rule is not done until all of these exist:

1. A class in the right module of `pythoncheck/rules/`, on the base that fits (`Rule`, `TokenRule`, `TreeRule` or `NodeRule`), with
   one hook.
2. The rule's entry in `pythoncheck/data/rules.json`: `make py-import FAMILY=...` copies it from the standard, then `make py-docs`.
3. A clause list in `tools/clauses/`, and the samples it names: `testdata/golden/PYT-<ID>/pass/` and `fail/`, each with its
   `.expected` file.
4. The class in `pythoncheck/rules/registry.py`, and its module in the architecture table.
5. A failing file in `corpus/failures/` (and a near-miss in `corpus/near-miss/` when the rule has a likely false alarm), then
   `make py-corpus`, and a test class for positions and edge cases. The file must break the new rule. It may break others when the
   fault cannot be shown alone; the manifest then lists them.
6. `make py-clauses`, then `make py-test` and `make py-branch`.

The checker's own code must meet the standard: a new file with a finding fails `tests/test_own_standard.py`.

Any change to a golden result needs a `CHANGELOG.md` entry. A rule's text or behaviour changes only with Jon's approval.

## Tools each test needs

Python 3.12 or later, and nothing else. The tests use only the standard library. CI (`.github/workflows/python-test.yml`) runs
`make py-test` on six cells, `make py-branch` and `make py-complexity` on one, and `make py-run` and `make py-docs` (the file must
not change). It compares the verdict on the corpus across the cells, which must be byte-identical. It also checks the build for
reproducibility and its checksum, and runs the built file on a fresh runner that has only the interpreter.

## Where things are

- `docs/python-standard.md`: the standard, for people who write Python
- `docs/design/`: solution design, test strategy, corpus plan, delivery plan
- `docs/decisions/`: one short note per decision
- `docs/releasing.md`: how a release is made
- `plugin/`: the source of the Claude plugin (skills, wrapper, hook); `make plugin-build` adds the checker, the standard and the reference files
- `corpus/`: 269 files: good, near-miss, failing (one for each rule), poor and legacy-style (`manifest.md`, `expected.json`). A failing file always breaks the rule in its name, and 45 of the 189 also break one to three other rules; the manifest lists them (`corpus/README.md`).
- `testdata/golden/`: a passing and a failing sample for every clause
- `testdata/comfort/`: the reference files
- `CHANGELOG.md`: what changed in each version
