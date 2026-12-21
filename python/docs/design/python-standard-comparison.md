# Python standard: comparison with linters and style guides

Status: first comparison, 29 November 2026, of the draft in `python-standard-rule-families.md`. Nothing here is approved.

## Sources

| Source | How it was read | Caveats |
| --- | --- | --- |
| Ruff rule list, <https://docs.astral.sh/ruff/rules/> | Read in full on 29 November 2026. The newest version named on the page is 0.17.5. | Ruff's `PL` codes are its port of pylint, so pylint is covered through them and was not read separately. |
| Google Python Style Guide, <https://google.github.io/styleguide/pyguide.html> | Read on 29 November 2026. Sections 1 to 3.12 were read verbatim. | Sections 3.13 to 3.19 and Part 4 came from a summary and are marked [S]. They should be re-read before anything rests on them. |
| PEP 8, <https://peps.python.org/pep-0008/>, and PEP 257, <https://peps.python.org/pep-0257/> | Read in full and verbatim on 29 November 2026 | Section 5 below. PEP 20 was not read. |
| mypy, pyright, bandit, flake8 plugins | Through ruff's ports (`ANN`, `S`, `B`, `SIM` and others) | Type checkers judge correctness, which is out of scope. Only annotation presence is compared. |

## Summary

- **Coverage.** About 90 of the roughly 110 draft rules checked have a ruff counterpart, and most of those are stable. Being well covered is not the point. The checker's value is one deterministic verdict with no configuration and no waivers, not new rules.
- **Draft only.** Ten draft rules have no ruff counterpart, so each needs its own reason in the standard: STRUCT-003, FUNC-010, FLOW-001, FLOW-004, NUM-002, RE-003, ERR-007, DYN-002, PERF-003 and PERF-006.
- **Ruff looser.** In five places ruff flags less than the draft: NAME-005, NUM-001, SCOPE-004, IMP-002 and FLOW-009.
- **Ruff preview only.** Eleven draft rules match only ruff preview rules, which are less settled practice: FUNC-004, CLS-007, DATA-002, DOC-004, CMT-004, RE-002, ERR-006, IO-001, PERF-002, and the import forms of IMP-006 and SEC-007.
- **Google conflicts.** Eleven places in the Google guide conflict with the draft, and section 3 lists them.
- **Gaps.** About 25 rules that one file can decide are missing from the draft, and section 4 lists them.

## 1. Draft rule by rule

"Same" means the source matches the draft. "Looser" means it flags less. "Partial" means it is related but covers less. A dash means the source is silent.

| Draft | Ruff | Google | Verdict |
| --- | --- | --- | --- |
| STRUCT-003 main guard | none | 3.17 agrees | Keep (house rule) |
| HDR-001 shebang | EXE001 to EXE005 | 3.7 agrees | Keep the text form only. EXE001 and EXE002 read the file's mode bit, which is not text. |
| HDR-005 suppression comments | PGH003, PGH004 (blanket only) | Allows `pylint: disable` | Keep, stricter (F5) |
| LAY-003 indentation | W191, E101 | 3.4 agrees | Keep |
| LAY-004 whitespace | W291, W292, W293 | – | Keep |
| LAY-005 line length | E501 (set by configuration) | 80 (3.2) | **Decide:** 80 or 88 |
| LAY-006 bidirectional characters | PLE2502 | – | Keep |
| NAME-001 snake_case | N802, N803, N806 (lowercase only) | 3.16 agrees | Keep |
| NAME-002 PascalCase, `Error` suffix | N801, N818 | 3.16, 2.4.4 agree | Keep |
| NAME-004 shadowed builtins | A001 to A006 | – | Keep |
| NAME-005 single letters | E741 (ambiguous `l`, `O`, `I` only) | Allows counters, `e`, `f` [S] | **Adopt Google's exceptions** |
| NAME-006 stdlib file name | A005 | – | Keep |
| IMP-001 wildcard | F403, F405 | – | Keep |
| IMP-002 relative | TID252 (parent modules only) | 2.2.4 agrees | Keep, stricter |
| IMP-003 top of file | E402, PLC0415 | – | Keep |
| IMP-004 groups and order | I001 | 3.13 agrees [S] | Keep |
| IMP-005 one per statement | E401 | 3.13 agrees [S] | Keep |
| IMP-006 banned modules | S301, S302, S312 (usage) | – | Keep |
| TYPE-001, 002 annotations | ANN001 to ANN206 | Public APIs at least [S] | Keep, stricter |
| TYPE-003 no `Any` | ANN401 | Allows `Any` (3.19.1) | Keep for public signatures only |
| TYPE-004 modern generics | UP006, UP007, UP045 | 3.19 agrees [S] | Keep |
| TYPE-005 PEP 695 | UP040, UP046, UP047 | – | Keep |
| TYPE-006 quoted annotations | UP037 | – | Keep |
| TYPE-007 type comments | PYI033 (stubs by default) | – | Keep |
| DOC-001 docstrings | D100 to D103 | 3.8.3 agrees. `@override` methods are exempt | **Exempt `@override`** |
| DOC-002 summary form | D300, D400 | 3.8.1 agrees | Keep |
| DOC-003 blank line | D205 | – | Keep |
| DOC-004 `Raises:` | DOC501 (preview) | Does not document API-violation errors (3.8.3) | **Drop or defer** |
| CMT-001 commented-out code | ERA001 | – | Keep |
| CMT-002 TODO form | TD002 author, TD003 link | `TODO(link): text`, no person or team (3.12) | **Decide:** ticket only (Google) or owner and ticket (ruff) |
| CMT-003 coding line | UP009 | – | Keep |
| CMT-004 comment spacing | E261, E262, E265 (preview) | 3.8.5 agrees | Keep |
| FUNC-001 complexity 8 | C901 | – | Keep |
| FUNC-002 lines | PLR0915 (statements) | About 40 lines, no hard limit | Keep, counted in lines (revised 30 November 2026) |
| FUNC-003 arguments | PLR0913, PLR0917 | – | Keep |
| FUNC-004 nesting | PLR1702 (preview) | – | Keep |
| FUNC-005 mutable or call defaults | B006, B008 | 2.12.4 agrees, including calls | Keep |
| FUNC-006 nested functions | – | Only to close over a local (2.6.4) | **Tighten to Google** |
| FUNC-007 assigned lambda | E731 | Lambdas allowed (2.10.4) | Keep, stricter |
| FUNC-008 returns | PLR0911 | – | Keep |
| FUNC-009 boolean keyword-only | FBT001 to FBT003 | – | Keep |
| FUNC-010 `reduce` | none | – | Keep (house rule) |
| CLS-003 mutable class attribute | RUF012 | – | Keep |
| CLS-004 `super()` | UP008 | – | Keep |
| CLS-005 `__eq__` and `__hash__` | PLW1641 | – | Keep |
| CLS-006 accessors | – | `@property` for trivial computations (2.13.4) | Keep. `@property` is not flagged. |
| CLS-007 no `self` | PLR6301 (preview) | No `staticmethod` (2.17.4) | **Change the fix to a module function only** |
| CLS-008 `__del__` | – | 2.19.4 agrees | Keep |
| CLS-009 abstract bases | B024 | 2.19.4 allows ABC | Keep |
| DATA-001 `NamedTuple` | PYI024 | – | Keep |
| DATA-002 dataclass proxy | B903 (preview) | Allows dataclasses | Keep as a proxy |
| FLOW-001 comprehensions | none | Multiple `for` or `if` clauses not allowed (2.7.4) | **Tighten to one `for` and one `if`** |
| FLOW-003 append loop | PERF401 | – | Keep as a proxy |
| FLOW-004 `match` proxy | none (SIM116 is the dictionary form) | – | Keep as a proxy, highest risk |
| FLOW-006 `else` after `return` | RET505 to RET508 | – | Keep |
| FLOW-007 loop `else` | PLW0120 (no `break` only) | – | Keep, stricter |
| FLOW-009 `global` and `nonlocal` | PLW0603 (`global` only) | Avoids mutable global state (2.5.4) | Keep, stricter |
| IDIOM-001 `range(len)` | SIM113 (a manual counter, not this form) | – | Keep |
| IDIOM-002 f-strings | UP031, UP032 | 3.10 agrees | Keep |
| IDIOM-003 `pathlib` | PTH100 to PTH124 | – | Keep |
| IDIOM-004 `None` and booleans | E711, E712 | 2.14.4 agrees | Keep |
| IDIOM-005 `type()` | E721 | – | Keep |
| IDIOM-006 `map` and `filter` | C417 (`map` only) | Prefers `operator` functions | Keep |
| IDIOM-007 `.keys()` | SIM118 | 2.8.4 agrees | Keep |
| IDIOM-008 `get` | RUF019, SIM401 | – | Keep |
| IDIOM-009 `with` | SIM115 | 3.11 agrees | Keep, and extend to sockets |
| IDIOM-010 naive datetime | DTZ001, DTZ003, DTZ005 | – | Keep |
| IDIOM-011 chained comparison | PLR1716 | – | Keep |
| NUM-001 magic numbers | PLR2004 (comparisons only) | – | Keep, stricter. Test on the corpus. |
| NUM-002 repeated strings | none | – | Keep (house rule) |
| RE-001, 004, 005, 006 | none | – | Keep (house rules) |
| RE-002 raw string | RUF039 (preview), W605 | – | Keep |
| RE-003 compile once | none | – | Keep (house rule) |
| ERR-001 bare `except` | E722 | 2.4.4 agrees | Keep |
| ERR-002 broad `except` | BLE001 | 2.4.4 agrees | Keep |
| ERR-003 empty handler | S110, S112 | – | Keep |
| ERR-004 `raise from` | B904 | – | Keep |
| ERR-005 jump in `finally` | B012, PLE0116 | – | Keep |
| ERR-006 short `try` | PLW0717 (preview) | 2.4.4 agrees | Keep |
| ERR-007 `BaseException` | none | – | Keep (house rule) |
| ERR-008 exit only in `main` | PLR1722 (form only) | – | Keep |
| ERR-009 `assert` | S101 | 2.4.4 agrees. Tests are fine | Keep, not in the test profile |
| ERR-010 plain `Exception` | TRY002 | – | Keep |
| LOG-002 root logger | LOG015 | – | Keep |
| LOG-003 lazy arguments | G004 | 3.10.1 agrees | Keep |
| LOG-005 `print` | T201 | – | Keep for libraries |
| LOG-006 `logger.exception` | TRY400 | – | Keep |
| DYN-001 `eval` and `exec` | S307, S102 | 2.19.4 agrees | Keep |
| DYN-002 `__import__` | none | 2.19.4 (reflection) | Keep |
| DYN-003 literal `getattr` | B009 (the reverse case) | 2.19.4 agrees | Keep |
| DYN-006 metaclasses | – | 2.19.4 agrees | Keep |
| IO-001 encoding | PLW1514 (preview) | – | Keep |
| IO-002 no shell | S602, S604 | – | Keep |
| IO-003 `check` and `timeout` | PLW1510 (`check` only) | – | Keep |
| IO-004 `os.system` | S605 | – | Keep |
| IO-005 network timeout | S113 | – | Keep |
| SEC-001 to SEC-007 | S501, S303, S324, S306, S311, S506, S105 to S107, S313 to S319 | – | Keep |
| SCOPE-001 to SCOPE-006 | F401, F841, RUF059, F821, F811, B023, ARG001 to ARG005 | – | Keep |
| PERF-001 | FURB192 | – | Keep |
| PERF-002 | PLR6201 (preview) | – | Keep |
| PERF-003 `len() == 0` | none (PLC1802 is the reverse) | 2.14.4 agrees | Keep |
| PERF-004 | C419 | – | Keep |
| PERF-005 | PERF101, C411 | – | Keep |
| PERF-006 string `+=` | none | 3.10 agrees | Keep |

## 2. Where the draft is stricter than the sources

These are deliberate, because there are no waivers. Each needs a sentence of rationale in the standard:

- HDR-005 bans every suppression comment.
- TYPE-001 and TYPE-002 require annotations on every function, not only public ones.
- TYPE-003 bans `Any` in public signatures.
- FUNC-007 bans an assigned lambda.
- FLOW-007 bans every loop `else`.
- FLOW-009 bans `global` and `nonlocal`.
- NUM-001 covers every numeric literal, not only those in comparisons.
- The DYN family as a whole.

## 3. Decisions the comparison raises

| # | Question | Recommendation |
| --- | --- | --- |
| 1 | Line length 80 (Google), 79 (PEP 8) or 88 (Black, ruff) | **88.** The formatter that will be used defaults to it, and an 80-column rule would fight it. |
| 2 | TODO names a person (ruff TD002) or only a ticket (Google 3.12) | **Ticket only:** `# TODO(ABC-123): text`. A ticket outlives a person and is easy to check. |
| 3 | Import modules only, not names (Google 2.2) | **Do not adopt.** PEP 8 and most of the community use `from x import y`, so it would fail most existing code. |
| 4 | Single-letter names | **Adopt Google's exceptions:** loop counters, `e` in `except`, `f` in `with open`, private `TypeVar`s. |
| 5 | Comprehension clauses | **Adopt Google:** one `for` and at most one `if`. |
| 6 | Nested functions | **Adopt Google:** only when closing over a local other than `self` or `cls`. |
| 7 | CLS-007 fix | **Module function only**, since Google bans `staticmethod`. |
| 8 | DOC-004 `Raises:` | **Defer.** Ruff has it only in preview and Google narrows it. |
| 9 | `@override` methods and docstrings | **Exempt** methods marked `typing.override` from DOC-001. |
| 10 | Docstring sections | **Adopt Google's `Args:`, `Returns:`, `Yields:`, `Raises:`** as the one docstring style, so there is a fixed shape to check. |
| 11 | `pytest` style in the test profile | **Adopt a small PT set**, starting with PT011 (`pytest.raises` too broad). |

## 4. Gaps: rules to add

Each of these can be decided from one file. "Ruff" means a stable ruff rule exists; "Google" cites its section.

| Proposed family | Rule | Source |
| --- | --- | --- |
| LAY | No semicolons; one statement per line | Google 3.1, 3.14 [S] |
| LAY | No backslash line continuation | Google 3.2 |
| LAY | No redundant parentheses (`if (x):`, `return (x)`) | Google 3.3 |
| LAY | One quote character throughout a file; `"""` for multi-line strings | Google 3.10 |
| LAY | A single-element tuple has a trailing comma | Google 3.4.1 |
| TYPE | No implicit `Optional` (`x: str = None`) | RUF013, Google 3.19 [S] |
| TYPE | Generic types are parameterised (`list[str]`, not `list`) | Google 3.19.15 [S] |
| DOC | A generator's docstring has `Yields:`, not `Returns:` | Google 2.9.4 |
| FUNC | Calls in defaults (already in FUNC-005); the fix text should cite B008 | B008, Google 2.12.4 |
| FLOW | No expression statements with no effect | B018 |
| FLOW | Collapsible nested `if` | SIM102 |
| FLOW | `if c: return True else: return False` is `return c` | SIM103 |
| FLOW | Nested `with` blocks are one `with` | SIM117 |
| FLOW | No `return None` at the end of a function | PLR1711 |
| FLOW | `zip` passes `strict=` | B905 |
| SCOPE | A `for` target is not reassigned in its body | PLW2901 |
| SCOPE | An unused loop variable is named `_` | B007 |
| IDIOM | No `is` with a literal | F632 |
| IDIOM | No `str()` or `repr()` inside an f-string; use `!s` or `!r` | RUF010 |
| IDIOM | `dict()`, `list()`, `tuple()` with no arguments are literals | C408 |
| DATA | No mutable dataclass defaults | RUF008 |
| SEC | No `breakpoint()`, `pdb` or `ipdb` | T100 |
| SEC | No SQL built by string formatting | S608 |
| SEC | No binding to `0.0.0.0` in a literal | S104 |
| SEC | No hard-coded `/tmp` paths | S108 |
| LAY | No confusable Unicode characters in strings, comments or names | RUF001 to RUF003 |
| ERR | No exception constructed and not raised | PLW0133 |
| IMP | No import used at run time inside `if TYPE_CHECKING:` (extends IMP-007) | TC004 |
| TEST | `pytest.raises` names a specific exception and a `match=` | PT011 |

The Google rules on blank lines, spaces inside brackets and alignment are left to the formatter, as decision 3 in the draft proposes.

## 5. PEP 8 and PEP 257

**Where they agree with the draft.** Four-space indentation. Imports grouped as standard library, third party and local. No wildcard imports. snake_case, CapWords and UPPER_CASE names. An `Error` suffix on exceptions. No `l`, `O` or `I` as names. `is None`. `def` rather than an assigned lambda. `isinstance`. Block comments start with `# `, and inline comments have at least two spaces before the hash. Docstrings use `"""`, with the closing quotes on their own line in a multi-line docstring. The module docstring comes first. Absolute imports are recommended.

**Where they differ from the draft.**

| Topic | PEP 8 or PEP 257 | Draft |
| --- | --- | --- |
| Line length | 79 for code, 72 for comments and docstrings. A team may agree on up to 99, with comments still wrapped at 72 | 88 for everything |
| `from x import a, b` | Explicitly allowed | IMP-005 as written forbids it |
| Relative imports | Explicit relative imports are "an acceptable alternative" | Banned |
| `Error` suffix | Only "if the exception actually is an error" | Every exception |
| Single letters | Type variables such as `T` are normal | Banned |
| Bare `except` | Allowed when the handler logs the traceback or cleans up and re-raises | Banned |
| Backslash continuation | Allowed for `with` (before 3.10) and `assert` | Not addressed (proposed ban) |
| Semicolons | Discouraged, but one appears in a "Correct" example | Not addressed (proposed ban) |
| Quotes | "Pick a rule and stick to it", using the other quote to avoid backslashes | Not addressed (proposed: one character per file) |
| One-line docstring | No blank line before or after, and closing quotes on the same line | DOC-003 must say "multi-line only" |
| Summary mood | Imperative ("Return", not "Returns") | Not addressed |
| Private methods | A comment after `def`, not a docstring | Not addressed |
| Script docstring | Usable as the usage message | HDR-004 agrees |
| Module docstring | Lists the exported names with one-line summaries | Not addressed |
| Docstring sections | Not prescribed. PEP 257's own example uses `Keyword arguments:` | Google sections proposed |
| "A Foolish Consistency" | Allows ignoring a guideline for four reasons | No waivers, so this cannot be adopted |

**Decidable recommendations the draft lacks.**

- `not x is None` becomes `x is not None`.
- `is True` and `is False` become the value itself.
- `if len(seq):` becomes `if seq:`.
- A slice compared to a string becomes `startswith` or `endswith`.
- Every `return` in a function returns an expression, or none does.
- A class implements all six rich comparisons or uses `functools.total_ordering`.
- The first argument is `self` for methods and `cls` for class methods.
- No `.errno ==` checks; catch the `OSError` subclass instead.
- A single-element tuple has a trailing comma.
- Dunders (`__all__`, `__version__`) go after the docstring and before the imports, except `from __future__`.

**Too subjective to enforce.**

- Using blank lines and comments "sparingly".
- Comments written as complete sentences.
- Which continuation-indent style to use.
- Keeping `try` bodies to the "absolute minimum" as a quality judgement, rather than as a number.
- Using one-line docstrings only for "really obvious cases".
- Choosing between public and internal interfaces.

All the layout options are left to the formatter.

## Next step

Once the decisions in `python-standard-decisions.md` are settled, the draft will be revised: the gaps added, Google's tighter limits adopted where agreed, and DOC-004 deferred. The ten house rules with no counterpart, and the eleven that rest on ruff preview rules, will then be tested on a corpus. Before the standard is written, the [S] sections of the Google guide should be read directly.

Section 3 is superseded by `python-standard-decisions.md`, which merges in the PEP 8 and PEP 257 findings.
