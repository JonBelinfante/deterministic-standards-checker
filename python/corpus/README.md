# The corpus

The files that the checker is tested against (corpus plan, version 1.0). The checker never runs them.

| Folder | Files | What they are |
| --- | --- | --- |
| `good/` | 24 | Eight scripts, eight libraries and eight tests that pass every rule. |
| `near-miss/` | 40 | Code that looks like a fault and is not. The name says the rule that it guards. |
| `failures/` | 189 | One failing file for each rule, named for it. Every file breaks its own rule. 144 break only that rule, and 45 also break one to three others. |
| `poor/` | 8 | Untidy files that break many rules. |
| `legacy/` | 8 | Files in the style of older Python: `%` formatting, `os.path`, `typing.List`. |

## A failing file may break more than its own rule

The corpus plan asked for a failing file to break exactly one rule. That holds for 144 of the 189 files. The other 45 break their target and also one to three other rules. Jon accepted this on 2 December 2026.

It happens because some faults cannot be shown alone. An unused import needs an import, and an import that is out of order needs a second import, which may then be unused. A file made to break exactly one rule would have to be contrived, and nobody would write it.

What stays true:

- Every failing file breaks the rule in its name. `tests/test_corpus.py` checks it.
- Every rule has a failing file.
- The extra rules are never hidden. `manifest.md` has a row for each file with its target and every rule it breaks, so a reader can see which files are single-rule.
- A change of the checker that makes a file break a different set of rules shows in `expected.json`, and the test fails until the record is rewritten and the difference is read.

`expected.json` and `manifest.md` record what each file breaks. They are written by `make py-corpus` (`python3.12 -B -m tools.make_corpus`) and checked by `tests/test_corpus.py`. A file that breaks a rule that its name does not give, or a rule that has no failing file, fails the test.

The names carry the target. A failing file is `f_<family>_<number>_<what>.py`, and a test is `test_f_...`. A near-miss is `near_<family>_<number>_<what>.py`. The two file name rules, NAME-006 and NAME-009, have folders, `f_name_006/json.py` and `f_name_009/bad-name.py`, because the name of the file is the fault.

Hostile inputs (invalid UTF-8, deep nesting, a very large integer, a null byte) are made by the tests, because a text file cannot hold them reliably.
