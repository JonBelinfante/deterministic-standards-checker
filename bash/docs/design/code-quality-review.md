# Code review of the Python checker

<!-- toc -->

- [1. Observability (constitution P8)](#1-observability-constitution-p8)
- [2. Comments and documentation](#2-comments-and-documentation)
- [3. Complexity](#3-complexity)
- [4. Where common code can be shared](#4-where-common-code-can-be-shared)
- [5. Modern and idiomatic Python](#5-modern-and-idiomatic-python)
- [6. Keeping to "parse, don't grep" (constraint 4)](#6-keeping-to-parse-dont-grep-constraint-4)
- [7. Order I would take them in](#7-order-i-would-take-them-in)
- [8. Done on 12 November 2026](#8-done-on-12-november-2026)
- [9. Done on 12 November 2026 (proposals 6 and 7)](#9-done-on-12-november-2026-proposals-6-and-7)

<!-- tocstop -->

11 November 2026 · for Jon Belinfante · measured on `bashcheck/` (57 files, 8,741 lines, 202 classes, 499 functions)

Proposals 1 to 5 were approved and done on 12 November 2026 (section 8). Proposals 6 and 7 are open. The numbers come from a script that reads the syntax tree. The complexity score counts each `if`, loop, `and`/`or`, comprehension, `with` and `except` once. So it runs slightly higher than the textbook figure. Read it as a ranking, not as an exact measure.

## 1. Observability (constitution P8)

P8 says that, for the checker itself, observability means every finding names its rule, principle, exact location and reason. It also says that the checker writes no run log of its own. The reason is that a log carries a time, and determinism forbids that. So a rule class has **no logging by design**, and adding any would break the determinism constraint.

What I checked instead: all 12,620 findings the failing samples produce. Every one carries the rule identifier (ID), principle, line, column, a detail text, the reason and the fix. There are 681 distinct detail texts, so the detail says what is wrong at that place, not just which rule fired. **Result: meets P8.**

## 2. Comments and documentation

| Measure | Result |
| --- | --- |
| Modules with a docstring | 57 of 57 |
| Rule classes with a docstring | 160 of 160 |
| Other classes without a docstring | 21 of 42 (small data classes and exceptions) |
| Functions with a docstring | 131 of 499 |
| Functions with a return type | 444 of 499 (89%) |
| Methods in rule classes without a docstring | 211 of 226. Of these, 141 are `check`, which the class docstring covers. |

The weak point is the **private helpers of the complex rules**. Of the 27 rule methods scoring above 15, 22 have no docstring (for example `Unu001.check`, `Arr001._mapfile`, `Sec001.check`, `Cfg008.check`, `Plt002.check`, `Wsp005.faults`, `Cli005.check`, `Wsp006._row`, `Ver001.check`). Those are where a maintainer needs the words. **Proposal 1:** give every method scoring above 10 (65 in rule classes, 60 of them without a docstring) a one-line docstring saying what it decides.

## 3. Complexity

| Score | Functions (all code) | Methods in rule classes |
| --- | --- | --- |
| above 10 | 99 | 65 |
| above 15 | 41 | 27 |
| above 20 | 17 | 12 |
| above 30 | 2 | 0 |

Longest functions: only 2 exceed 60 lines. Nesting of four levels or more: 74 functions.

Most complex, in order:

| Score | Where | Comment |
| --- | --- | --- |
| 49 | `outline/parser.py::_read_parts` | The word reader. Complex because shell words are. Split by kind of part. |
| 48 | `statements.py::writes` | Every way Bash sets a variable in one function. Split one helper per kind of write. |
| 30 | `outline/parser.py::_read_dollar` | Splits naturally into `$(`, `${`, `$((` and `$name`. |
| 28 | `Unu001.check` (`rules/unu.py`) | Does collection and judgement together. |
| 28 | `Wsp003._grouping_parentheses`, `Lay002._group` | Several shapes in one function. |
| 27 to 21 | `Cfg006._uses`, `Arr001._mapfile`, `Sec001.check`, `Cfg008.check`, `Plt002.check`, `Wsp005.faults`, `Cli005.check`, `Wsp006._row`, `Sec002.check` | Each mixes finding the candidates with deciding. |

**Proposal 2:** split the twelve rule methods above 20 and the two parser functions above 30 into named steps, so that none scores above 15. The change should not alter any result, and the 1,042 tests and the samples would show it. This is real work (about a day) and I recommend doing it before the code is changed again by anyone else.

## 4. Where common code can be shared

| Pattern | How often | Proposal |
| --- | --- | --- |
| The guard `tree = source.outline` then `if tree is None: return Outcome()` | 83 times, in 97 of the 160 rules | **3. A `TreeRule` base class** whose `check` does the guard and calls `check_tree(tree, config)`. About 250 lines go, and a new rule cannot forget the guard. |
| `outcome = Outcome()` then fill in | 80 | Disappears with proposal 3 if `check_tree` returns a list of findings and the base sets `applicable`. Needs care: some rules decide applicability separately. |
| Loop over commands: `for node in calls(tree): name, args = effective_command(node)` | 34 rules use `calls` or `external_commands` | **4. A `CommandRule` base class** with `commands = ("ln",)` and a `check_command(node, name, args)` hook. PLT-005, BAN and SEC rules shrink most. |
| `_executable_tree(source)`, defined three times (`stx.py`, `cli.py`, `err.py`) | 3 copies | **5. One function in `header.py`.** The copies are not identical: the one in `stx.py` also demands a non-empty body, the others do not. Merging is a behaviour question about empty executables and needs your decision before any change. |
| `_plural` in `lay.py` and `prs.py` | 2 copies | Move to one place. Trivial. |
| `Finding(...)` built with an f-string that names the item | 77 sites | Not worth abstracting; the detail text is the rule's own message. |
| Two `parse` functions (`config.py`, `outline/parser.py`) | 2 | Different jobs. Rename one to avoid confusion. |

No two function bodies in the package are identical, so there is no copy-and-paste bloat beyond the patterns above.

## 5. Modern and idiomatic Python

Good: `from __future__ import annotations` is in every file that has annotations (the other five are empty or one-line modules). Frozen dataclasses are used for `Finding`, `RuleInfo` and `Principle`. F-strings are used throughout (173), and there is no bare `except`, no mutable default arguments and no `.format`. The hot classes have slots, and `pathlib` handles the one path the catalogue needs.

Small things: 37 imports of `List`, `Dict`, `Optional`, `Tuple`, `Set` from `typing` could be the built-in forms (`list[str]`, `str | None` once Python 3.10 is the floor; `list[str]` already works on 3.9 with the future import). The four `%` uses are building regular expressions, which is fine. **Proposal 6 (optional):** change to built-in generics for `List`, `Dict`, `Tuple` and `Set`; leave `Optional` until 3.10 is the minimum. Cosmetic, no result changes.

## 6. Keeping to "parse, don't grep" (constraint 4)

Eleven rule modules read the lines of the file, not only the tree: `wsp`, `fmt`, `lay`, `hdr`, `stx`, `pip`, `prs`, `hdc`, `nam`, `req` and `opt`. Most of this is right. Layout rules are about text, comments are not in the tree, and PRS-002 is about bytes. Three places decide something meaningful from text, and a comment could fool them:

- `opt.py:17` and `stx.py:37`: an `if` is taken as the version guard if the text of its lines contains `BASH_VERSINFO`.
- `stx.py:39`: the configuration-file line is recognised by comparing the joined text of an `andor` node to one string.

**Proposal 7:** recognise both from the tree (the words of the test and the command) when these files are next touched. The version guard and the `source` line are canonical blocks, so `blocks.py` could do it.

## 7. Order I would take them in

1. Proposals 1 and 2 (docstrings and splitting) go together, because the tests already pin the behaviour.
2. Proposals 3 and 4 (the two base classes), then re-run the tests; they remove the most code.
3. Proposal 5 after your answer on empty executables.
4. Proposals 6 and 7 when convenient.

None of this changes a rule's behaviour except possibly 5. The full suite and the sample files are the safety net.

## 8. Done on 12 November 2026

Jon approved proposals 1 to 5. After each step, the full suite passed. The checker's verdict on 1,486 sample scripts was byte-for-byte the same as before, so no result changed.

| Proposal | Result |
| --- | --- |
| 1. Docstrings | Every function scoring above 10 now has one (64 added). |
| 2. Split the complex functions | No function scores above 20 (it was 16); 25 score above 15 (it was 41). The parser's word reader (49) and `$` reader (30), `writes` (48) and the 13 rule methods above 20 are now short steps with names. |
| 3. `TreeRule` | 83 rules no longer repeat the parse guard; they write `check_tree`. |
| 4. `CommandRule` | Six rules about particular commands (OPT-002, PLT-004, PLT-005, SEC-002, SEC-005, SEC-007) write `check_command`. The other command loops differ too much to share one shape. |
| 5. One `executable_tree` | One function in `header.py`, in place of three copies. An executable with no statement is not applicable to every executable-only rule. |

Also done: one `plural` helper in `rules/base.py` in place of two copies, and the unused imports in the rule modules are gone.

## 9. Done on 12 November 2026 (proposals 6 and 7)

| Proposal | Result |
| --- | --- |
| 6. Built-in generics | `List`, `Dict`, `Tuple` and `Set` are now `list`, `dict`, `tuple` and `set` in annotations across the package, tests and tools (40 files). `Optional` stays until Python 3.10 is the minimum. |
| 7. Version guard and `source` line from the tree | `blocks.is_version_guard` reads the words of the `if` condition, and `blocks.is_config_load` compares the comment-free code of the line, in place of three text searches in `opt.py`, `stx.py` and `tier.py` (and `blocks.py`). `lay.py` and `cfg.py` now use the same helpers. A comment that mentions `BASH_VERSINFO` no longer makes an `if` a version guard. |

After each change the suite passed and the verdict on 1,672 sample scripts was byte-for-byte the same, so no result changed.
