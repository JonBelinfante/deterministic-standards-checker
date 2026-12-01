# The corpus

The files that the checker is tested against (corpus plan, version 1.0). The checker never runs them.

| Folder | Files | What they are |
|---|---|---|
| `good/` | 24 | Eight scripts, eight libraries and eight tests that pass every rule. |
| `near-miss/` | 40 | Code that looks like a fault and is not. The name says the rule that it guards. |
| `failures/` | 189 | One failing file for each rule, named for it. A file breaks its own rule and may break others. |
| `poor/` | 8 | Untidy files that break many rules. |
| `legacy/` | 8 | Files in the style of older Python: `%` formatting, `os.path`, `typing.List`. |

`expected.json` and `manifest.md` record what each file breaks. They are written by `make py-corpus` (`python3.12 -B -m tools.make_corpus`) and checked by `tests/test_corpus.py`. A file that breaks a rule that its name does not give, or a rule that has no failing file, fails the test.

The names carry the target. A failing file is `f_<family>_<number>_<what>.py`, and a test is `test_f_...`. A near-miss is `near_<family>_<number>_<what>.py`. The two file name rules, NAME-006 and NAME-009, have folders, `f_name_006/json.py` and `f_name_009/bad-name.py`, because the name of the file is the fault.

Hostile inputs (invalid UTF-8, deep nesting, a very large integer, a null byte) are made by the tests, because a text file cannot hold them reliably.
