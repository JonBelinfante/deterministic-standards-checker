# Python standard: decisions to make

Status: all decided by Jon, 29 November 2026. These are drawn from the draft rule families, the comparison with ruff and the Google guide, and a full reading of PEP 8 and PEP 257. Each has a recommendation. Jon decides.

## A. Foundations

| # | Decision | Options | Recommendation |
| --- | --- | --- | --- |
| A1 | Python version | Judged baseline and checker minimum both 3.12; or 3.9 for both | **3.12 for both.** The other three checkers stay at 3.9. |
| A2 | Profiles | `script`, `library`, `test`, named by the caller; or one rule set | **Three profiles, named by the caller.** |
| A3 | Suppression comments | Ban all, including `noqa`, `type: ignore`, `pragma: no cover`; or allow some | **Ban all** (F5, as Bash HDR-005). |
| A4 | Regex validity (RE-004) | The checker calls `re.compile` on a literal pattern; or skip the rule | **Allow it.** A pattern is data, not code. Record it as a decision note under F9 and AC12. |
| A5 | Proxy rules (DATA-002, DATA-004, DATA-005, FLOW-003, FLOW-004, SEC-004, SEC-007, SCOPE-006, DYN-006) | Keep in version 1; or keep only those that pass a corpus test | **Corpus test first.** A proxy that flags fine code is dropped. |
| A6 | Leaving layout to a formatter | Judge only what a formatter does not settle; or judge all layout | **Formatter owns layout** (blank lines, spacing, alignment, operator breaks, closing brackets). |

**Decided by Jon on 29 November 2026: A1 to A6 as recommended.**

## B. Layout

| # | Decision | Options | Recommendation |
| --- | --- | --- | --- |
| B1 | Line length | 79 and 72 (PEP 8), 80 (Google), 88 (Black, ruff), 99 (PEP 8 team limit) | **88 for code and comments alike.** One number, matching the formatter. This is a deliberate departure from PEP 8's 79 and 72. |
| B2 | Quotes | One character per file; double quotes except where the string contains one; or leave it to the formatter | **Double quotes, except to avoid a backslash** (PEP 8's own exception, and what Black writes). |
| B3 | Backslash continuation | Ban; or allow for `with` and `assert` (PEP 8) | **Ban.** Since Python 3.10, `with` takes parentheses. For `assert`, the condition and the message are each put in their own parentheses, never the two together, which makes a tuple that is always true. |
| B4 | Semicolons and compound statements (`if x: y()`) | Ban; or follow PEP 8's loose wording | **Ban both.** |
| B5 | Trailing commas | Require one on a single-element tuple only; or more | **Single-element tuple only.** Leave the rest to the formatter. |

**Decided by Jon on 29 November 2026:**

- **B1: PEP 8 line lengths, not the recommendation.** Code is at most 79 characters. Comments and docstrings are at most 72. The 72 limit applies to every line of a docstring and to every line whose only token is a comment. An inline comment counts towards the 79 limit of its code line. A formatter used with this standard has to be set to 79, because Black and ruff default to 88. The skills and the README will say so.
- **B2 to B5 as recommended.**

## C. Imports

| # | Decision | Options | Recommendation |
| --- | --- | --- | --- |
| C1 | `from x import a, b` | Allow (PEP 8); or one name per line | **Allow.** IMP-005 becomes "one module per statement". |
| C2 | Relative imports | Ban (Google); or allow explicit relative imports (PEP 8) | **Ban.** It is simpler, and stricter than PEP 8 on purpose. |
| C3 | Import modules only, not names (Google 2.2) | Adopt; or don't | **Don't adopt.** It would fail most existing code. |
| C4 | `__all__` in libraries | Required (PEP 8 "should"); or optional | **Required.** It is placed after the docstring and before the imports, except `from __future__`. |

**Decided by Jon on 29 November 2026: C1 to C4 as recommended.**

## D. Naming

| # | Decision | Options | Recommendation |
| --- | --- | --- | --- |
| D1 | Single-letter names | Ban all; or allow a fixed list | **Fixed list:** `i`, `j`, `k` as loop counters, `e` in `except`, `f` in `with`, `_`, and single capital type variables (`T`, `K`, `V`). Never `l`, `O` or `I`. |
| D2 | Exception suffix | `Error` on every exception; or only on errors (PEP 8) | **`Error`, or `Warning` for warning classes.** |

**Decided by Jon on 29 November 2026: D1 and D2 as recommended.**

## E. Docstrings and comments

| # | Decision | Options | Recommendation |
| --- | --- | --- | --- |
| E1 | Docstring sections | Google (`Args:`, `Returns:`, `Yields:`, `Raises:`); NumPy; or none | **Google.** PEP 257 prescribes no format, and one shape is easy to check. |
| E2 | Imperative summary ("Return", not "Returns") | Check against a fixed word list (as ruff D401 does); or don't check | **Don't check in version 1.** A word list is a heuristic, not a bright line. |
| E3 | Private functions and methods | Docstring required; comment required (PEP 8); or nothing | **Nothing required.** |
| E4 | Methods marked `@override` | Exempt from DOC-001; or not | **Exempt** (Google 3.8.3.1). |
| E5 | `Raises:` section (DOC-004) | Require it for direct raises; or defer | **Defer.** Ruff has it only in preview, and Google narrows it. |
| E6 | The module docstring lists the exports (PEP 257) | Check it against `__all__`; or don't | **Don't.** It duplicates `__all__`. |
| E7 | TODO form | `TODO(owner)` (ruff); `TODO(ticket)` (Google); or both | **Ticket only:** `# TODO(ABC-123): text`. |

**Decided by Jon on 29 November 2026: E1 to E7 as recommended.**

## F. Code structure

| # | Decision | Options | Recommendation |
| --- | --- | --- | --- |
| F1 | Comprehension clauses | At most two `for` (draft); or one `for` and one `if` (Google) | **One `for`, one `if`.** |
| F2 | Nested functions | Depth 2 (draft); or only to close over a local (Google) | **Only to close over a local** other than `self` or `cls`. |
| F3 | A method that does not use `self` | Fix it with `@staticmethod`; or with a module function | **Module function** (Google bans `staticmethod`). |
| F4 | Bare `except` | Ban; or allow the two PEP 8 cases | **Ban.** `except BaseException:` followed by `raise` covers PEP 8's cases. |
| F5 | Return consistency (PEP 8) | Add; or not | **Add.** Either every `return` returns a value, or none does. |
| F6 | Rich comparisons (PEP 8) | Add (all six, or `total_ordering`); or not | **Add.** |
| F7 | `Any` | Ban in public signatures (draft); or allow (Google) | **Ban in public signatures only.** |
| F8 | Every function annotated | All functions (draft); or public only (Google) | **All functions.** *Revised by Jon, 30 November 2026: public functions and methods only.* |

**Decided by Jon on 29 November 2026: F1 to F8 as recommended. F8 revised on 30 November 2026 (see the table).**

## G. Numbers

All of these are fixed in the checker, with no configuration.

| # | Threshold | Draft | Source |
| --- | --- | --- | --- |
| G1 | Cyclomatic complexity | 8 | Repository decision 003 |
| G2 | File length | 500 lines | house |
| G3 | Lines per function | 40 | Google says about 40 lines. *Revised by Jon, 30 November 2026: lines, not statements.* |
| G4 | Parameters | 5 | pylint's default |
| G5 | Block nesting | 3 | house |
| G6 | `return` statements | 4 | house |
| G7 | `try` body | 5 statements | house |
| G8 | Methods and public attributes per class | 15 and 10 | house |
| G9 | Numbers allowed without a name | `0`, `1`, `-1`, `2` | house |
| G10 | Uses of a string literal before it must become a constant | 2 | house |
| G11 | Regex length before `re.VERBOSE` is needed | 40 | house |

**Decided by Jon on 29 November 2026: G1 to G11 as drafted.**

## Additions that need no decision

These come straight from PEP 8, ruff or Google. Each is decidable from one file and has no common legitimate exception. Jon agreed on 29 November 2026 that all of them go into the draft:

- `x is not None`, never `not x is None`.
- No `is True` or `is False`.
- `startswith` and `endswith`, never a slice compared to a string.
- `self` and `cls` as first arguments.
- No `.errno ==` checks.
- No implicit `Optional`.
- Generic types are parameterised.
- `Yields:` in generator docstrings.
- No expressions with no effect.
- Collapsible `if`.
- `return c`, not `if c: return True` then `return False`.
- One `with` for nested contexts.
- No final `return None`.
- `zip(strict=)`.
- A loop variable is not reassigned in the body.
- An unused loop variable is named `_`.
- No `is` with a literal.
- `!s` and `!r` in f-strings, not `str()` and `repr()`.
- Literals, not empty `dict()`, `list()` or `tuple()` calls.
- No mutable dataclass defaults.
- No `breakpoint()` or `pdb`.
- No SQL built by formatting.
- No literal `0.0.0.0`.
- No hard-coded `/tmp`.
- No confusable Unicode.
- No exception constructed and not raised.
- No run-time import inside `if TYPE_CHECKING:`.
- `pytest.raises` names a specific exception, in the test profile.

## Revisions of 30 November 2026

After a second reading of the Google guide, Jon decided:

- **Tests.** A test module, test class and `test_` function need no docstring (HDR-002, DOC-001).
- **Long lines.** A line holding only a URL, or one unbroken string literal, is exempt from LAY-005 and LAY-006.
- **G3.** A function is at most 40 lines, not 40 statements.
- **B6 (type aliases).** Either `type X = ...` or `X: TypeAlias = ...`.
- **F8.** Annotations are required on public functions and methods only, and not at all in the test profile.
- **Added from the Google guide (Jon, 30 November 2026):** STRUCT-008, LAY-013, NAME-009 to NAME-011, DOC-006 to DOC-008, IDIOM-017, DYN-007, DYN-008, and a wider TYPE-004. Module-level mutable state (Google 2.5) was not added; it is a proxy and needs the corpus test first.

Also decided on 30 November 2026, after the standard document was drafted:

- **STRUCT-002.** Names three forms newer than 3.12: type-parameter defaults, template strings and `except A, B:` without parentheses. The golden tests run on 3.12, 3.13 and 3.14. The SCOPE rules use the checker's own walk of the tree and never `symtable`.
- **IMP-004.** Two import groups: the standard library, then everything else.
- **CMT-001.** Narrowed to an assignment, a call with brackets, or a `def`, `class`, `if`, `for` or `while` header.
- **SEC-006.** Matches whole `_`-separated parts, as the Dockerfile "Sensitive name" does.
- **Profile (A2).** The file declares it with `# python-kind:` (STRUCT-009, one new rule; the draft is now 189 rules). This follows F7 and the Bash and Compose precedent, and replaces the caller naming the profile.
- **P8 for scripts.** No run-log rule in version 1. P8 is recorded as lightly covered (11 rules) and revisited with a real script as evidence.
- **IMP-003, IDIOM-003, FLOW-009, ERR-009 stand as drafted** (recommended on 30 November 2026; confirmed by Jon's approval of the standard on 30 November 2026). Checked on 183 files of the three house checkers and `tools/`: no `try: import`, no `assert` outside tests, three `global` or `nonlocal` uses (two lazy caches, which `functools.cache` replaces, and one closure counter), and 68 `os.path` calls, each with a `pathlib` form (`relative_to(walk_up=True)` covers `relpath` on 3.12). The only fix to the text is that FLOW-009 now names `functools.cache`. Optional dependencies are not needed, because the products have none at run time.
