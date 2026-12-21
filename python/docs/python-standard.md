# Python standard

<!-- toc -->

- [What every Python file must do](#what-every-python-file-must-do)
- [Definitions](#definitions)
  - [Profile](#profile)
  - [Public](#public)
  - [Function lines](#function-lines)
  - [URL-only line](#url-only-line)
  - [Sorted imports](#sorted-imports)
  - [Pinned lists](#pinned-lists)
  - [Thresholds](#thresholds)
- [1. What good looks like](#1-what-good-looks-like)
  - [1.1 A script](#11-a-script)
  - [1.2 A library](#12-a-library)
  - [1.3 A test](#13-a-test)
- [2. Structure (STRUCT rules)](#2-structure-struct-rules)
- [3. Header (HDR rules)](#3-header-hdr-rules)
- [4. Layout (LAY rules)](#4-layout-lay-rules)
- [5. Naming (NAME rules)](#5-naming-name-rules)
- [6. Imports (IMP rules)](#6-imports-imp-rules)
- [7. Typing (TYPE rules)](#7-typing-type-rules)
- [8. Docstrings (DOC rules)](#8-docstrings-doc-rules)
- [9. Comments (CMT rules)](#9-comments-cmt-rules)
- [10. Functions (FUNC rules)](#10-functions-func-rules)
- [11. Classes (CLS rules)](#11-classes-cls-rules)
- [12. Data shapes (DATA rules)](#12-data-shapes-data-rules)
- [13. Control flow (FLOW rules)](#13-control-flow-flow-rules)
- [14. Idioms (IDIOM rules)](#14-idioms-idiom-rules)
- [15. Magic values (NUM rules)](#15-magic-values-num-rules)
- [16. Regular expressions (RE rules)](#16-regular-expressions-re-rules)
- [17. Exceptions (ERR rules)](#17-exceptions-err-rules)
- [18. Logging and output (LOG rules)](#18-logging-and-output-log-rules)
- [19. Dynamism (DYN rules)](#19-dynamism-dyn-rules)
- [20. Input and output (IO rules)](#20-input-and-output-io-rules)
- [21. Security (SEC rules)](#21-security-sec-rules)
- [22. Scope (SCOPE rules)](#22-scope-scope-rules)
- [23. Waste (PERF rules)](#23-waste-perf-rules)
- [24. Tests (TEST rules)](#24-tests-test-rules)
- [Open questions](#open-questions)
- [Principles](#principles)
- [Dropped rule IDs](#dropped-rule-ids)
- [Version history](#version-history)

<!-- tocstop -->

Status: **version 2**, 7 December 2026. Jon Belinfante approved version 1 on 30 November 2026 (Repository decision 006) and version 2 on 7 December 2026. There are 189 rules in 23 families, and the checker, `pythoncheck`, checks every one of them. It is released as `python-v1.0.0`. What changed in each version, and why, is in the [version history](#version-history). Owner and approver: Jon Belinfante.

Principles are defined in [docs/deterministic-standards-constitution.md](../../docs/deterministic-standards-constitution.md): P1 Fail predictably, P2 Explicit over implicit, P3 Readable by the next person, P4 Consistent across the codebase, P5 Simple over clever, P6 Local and self-contained, P7 Separate configuration from code, P8 Observable.

Baseline: Python 3.12 or later (Python decision 001). The checker runs on Python 3.12 or later and judges code written for 3.12. The other three checkers stay at Python 3.9.

## What every Python file must do

If you read nothing else, read this. Each line is a requirement and the rules that check it.

| A Python file must | Rules |
| --- | --- |
| Parse as Python 3.12, with no newer syntax | STRUCT-001, STRUCT-002 |
| Be UTF-8 with no byte order mark, LF line endings, spaces for indentation, no trailing whitespace and one final newline | LAY-001 to LAY-004 |
| Keep code to 79 characters a line and comments and docstrings to 72, with one statement per line, double quotes and no backslash continuation | LAY-005, LAY-006, LAY-009 to LAY-013 |
| Contain no bidirectional-override or confusable characters | LAY-007, LAY-008 |
| Start with a module docstring, whose first line is one sentence | HDR-002, HDR-003 |
| Have no comment that silences a tool, no commented-out code and ticketed to-dos | HDR-005, CMT-001 to CMT-004 |
| Declare itself a script, library or test (`# python-kind:`), and follow the structure of that profile: a script has `main()` and a guard, a library has `__all__` and runs nothing on import | HDR-001, HDR-004, STRUCT-003, STRUCT-004, STRUCT-006, STRUCT-008, STRUCT-009 |
| Keep a fixed order: docstring, `__future__`, dunder assignments, imports, then the code; at most 500 lines | STRUCT-005, STRUCT-007 |
| Use absolute, explicit, grouped, sorted imports at the top, with no wildcard | IMP-001 to IMP-008 |
| Name things in the one style for each kind, with no shadowed builtins | NAME-001 to NAME-011 |
| Annotate public functions and methods, in current syntax, with no `Any` in a public signature | TYPE-001 to TYPE-009 |
| Document each public function, class and method in Google form, with the arguments, result and attributes listed | DOC-001 to DOC-008 |
| Keep functions short and simple: complexity 8, 40 lines, 5 parameters, nesting 3, 4 returns, no mutable default | FUNC-001 to FUNC-011 |
| Keep classes small and plain | CLS-001 to CLS-011, DATA-001 to DATA-003, DATA-006 |
| Use plain control flow and the standard idioms | FLOW-001 to FLOW-015, IDIOM-001 to IDIOM-017, PERF-001 to PERF-006 |
| Name its numbers and repeated strings | NUM-001, NUM-002 |
| Write regular expressions as raw literals that compile | RE-001 to RE-006 |
| Raise and catch exceptions precisely, and leave through `main()` | ERR-001 to ERR-012 |
| Log through a named logger with lazy arguments | LOG-001 to LOG-006 |
| Build no code or names at run time | DYN-001 to DYN-008 |
| Open files with an encoding, run processes without a shell, and set a timeout on a network call | IO-001 to IO-006 |
| Avoid the known hazardous calls, and keep secrets out of the source | SEC-001 to SEC-003, SEC-005 to SEC-011 |
| Define every name it reads, and use every name it binds | SCOPE-001 to SCOPE-005, SCOPE-007, SCOPE-008 |
| Test: name the exception a test expects | TEST-001 |

**The rule tables are generated.** The tables between the `rules:begin` and `rules:end` markers are written from `python/pythoncheck/data/rules.json` by `make py-docs`, and a test fails if they differ from that file.

**Every rule runs on every file of the profile it names.** The caller cannot choose, skip or add rules, and a failure in one rule never stops another from being checked. The one exception is a file that does not parse: it is judged by STRUCT-001 only, and every other rule is not applicable to it. A file passes only if no rule has a finding.

**Applicability.** A rule applies only where the file has something for it to check, and only in the profiles it names. A rule with nothing to check, or one of another profile, is *not applicable*. It produces no finding and cannot fail the file. The result lists it under `rulesNotApplicable`, so nothing is skipped silently. This is not a waiver. Nothing a file says can switch a rule off (F5).

**No dependence on the environment.** Every rule is decided from the one file alone. The file is parsed and never imported, run or evaluated. No other file is opened and no package is looked up. The one call that reads a value out of the file is `re.compile` on a literal pattern (RE-004; Python decision 002), and a pattern is data, not code.

## Definitions

### Profile

A file is judged as a `script`, a `library` or a `test`. A rule says where it applies: **S**, **L**, **T**, or **all**. A file states its profile in its first line, `# python-kind: script`, `library` or `test` (STRUCT-009). The checker never infers it. A file without a valid declaration fails STRUCT-009, and only the rules for all profiles are judged on it.

- **Script.** A file that is run: it has `main()` and a `__main__` guard.
- **Library.** A file that is imported: it declares `__all__` and runs nothing on import.
- **Test.** A file of tests. It needs no module docstring (HDR-002), no annotations (TYPE-001, TYPE-002), and no docstring on its test classes, `test...` functions and `unittest` hooks (DOC-001). It may use `assert` (ERR-009). The Profiles column of the rule tables says which other rules apply.

### Public

A function, method or class is public when its name does not start with `_` and it is not nested inside a function. A method is public when its class is public and its own name does not start with `_`, other than `__init__`.

### Function lines

The lines of a function, from its `def` line (or its first decorator) to its last line. Docstring and blank lines count.

### URL-only line

A line whose only content is a URL, or a single string literal with no whitespace in it. It is exempt from LAY-005, and a comment or docstring line holding only a URL is exempt from LAY-006. This follows Google 3.2.

### Sorted imports

Imports are sorted by the full module path, ignoring case, in two groups: the standard library, then everything else. A blank line separates the groups.

### Pinned lists

Three lists are part of the checker and never come from the running interpreter. They are fixed per version of the checker, so the output is the same on every supported interpreter (Python decision 006).

- **Standard-library module names** (IMP-004, NAME-006): the Python 3.12 list.
- **Builtin names:** NAME-004 uses the union of Python 3.12, 3.13 and 3.14 (159 names). SCOPE-003 uses the 3.12 list (157 names).
- **Confusable characters** (LAY-008): the checker's own list of Cyrillic and Greek letters and typographic punctuation that look like ASCII.

### Thresholds

These numbers are fixed in the checker. There is no configuration (PRD section 12).

| Name | Value | Rule |
| --- | --- | --- |
| Cyclomatic complexity | 8 | FUNC-001 |
| File length | 500 lines | STRUCT-005 |
| Function length | 40 lines | FUNC-002 |
| Parameters | 5, not counting `self` and `cls` | FUNC-003 |
| Block nesting | 3 | FUNC-004 |
| `return` statements | 4 | FUNC-008 |
| `try` body | 5 statements | ERR-006 |
| Class size | 15 methods and 10 public attributes | CLS-001 |
| Numeric literals allowed | 0, 1, -1 and 2 | NUM-001 |
| Repeated string literal | 2 times | NUM-002 |
| Regular expression length before `re.VERBOSE` | 40 characters | RE-005 |
| Line length | 79 for code, 72 for comments and docstrings | LAY-005, LAY-006 |

## 1. What good looks like

Every example in this section is meant to pass every rule that applies to its profile. The checker passed all three on 5 December 2026. No test holds them to that; the reference files that a test does hold are in `python/testdata/comfort/`.

### 1.1 A script

```python
#!/usr/bin/env python3
# python-kind: script
"""Print how many lines each named file has.

Usage:
    count_lines.py FILE...

Exit codes:
    0  every file was read.
    1  a file could not be read.
"""

import pathlib
import sys

EXIT_OK = 0
EXIT_UNREADABLE = 1


def count_lines(path: pathlib.Path) -> int:
    """Count the lines in a file.

    Args:
        path: The file to read.

    Returns:
        The number of lines.
    """
    return len(path.read_text(encoding="utf-8").splitlines())


def main() -> int:
    """Count the lines of each file named on the command line.

    Returns:
        The exit code.
    """
    for name in sys.argv[1:]:
        try:
            print(f"{name}: {count_lines(pathlib.Path(name))}")
        except OSError as e:
            print(f"{name}: {e}", file=sys.stderr)
            return EXIT_UNREADABLE
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
```

### 1.2 A library

```python
# python-kind: library
"""Count the lines in a text."""

__all__ = ["count_lines"]


def count_lines(text: str) -> int:
    """Count the lines in a text.

    Args:
        text: The text to count.

    Returns:
        The number of lines.
    """
    return len(text.splitlines())
```

### 1.3 A test

```python
# python-kind: test
import count_lines
import pytest


def test_count_lines_counts_each_line():
    assert count_lines.count_lines("a\nb\n") == 2


def test_count_lines_rejects_none():
    with pytest.raises(AttributeError, match="splitlines"):
        count_lines.count_lines(None)
```

## 2. Structure (STRUCT rules)

Make sure the file parses, is laid out in a fixed order and has one clear entry point.

<!-- rules:begin STRUCT -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| STRUCT-001 | The file parses as Python 3.12. A file that does not parse fails here and gets no other findings (F4). | A file the parser cannot read cannot be judged, and Python would reject it too. | Find the syntax error and correct it. The finding is always at line 1, column 1; `python3.12 -m py_compile FILE` names the line. | P1 | all |
| STRUCT-002 | No syntax newer than 3.12, judged identically on every supported interpreter. The checker rejects three forms by name, found from the tokens and the tree: type-parameter defaults (`def f[T=int]()`), template strings (`t"..."`) and `except A, B:` without parentheses. | The same file must get the same verdict on every supported interpreter, and a newer interpreter accepts syntax that 3.12 rejects. | Rewrite the construct in 3.12 syntax. | P1, P4 | all |
| STRUCT-003 | A script has one `main()` function and ends with `if __name__ == "__main__":` calling `sys.exit(main())` or `raise SystemExit(main())`. | A script with one entry point can be read from the bottom up and imported by a test without running. | Put the logic in `main()` and end the file with the guard. | P3, P5 | S |
| STRUCT-004 | A library or test has no `if __name__ == "__main__":` block, and no statements at module level other than imports, constants, definitions and `__all__`. | A library or test that runs code when imported has side effects the importer did not ask for. | Move the statements into a function. | P1, P5 | L, T |
| STRUCT-005 | The file is at most 500 lines (G2). | A long file hides what it holds, and is a sign that it has more than one job. | Split the file by job. | P3, P5 | all |
| STRUCT-006 | A library declares `__all__` as a literal list or tuple of strings, each naming a definition in the file (C4). | `__all__` states in one place what a library offers, so a reader and a tool agree on its public names. | Add `__all__ = [...]` listing each public definition. | P2, P3 | L |
| STRUCT-007 | Module order: docstring, then `from __future__` imports, then dunder assignments (`__all__`, `__version__`), then the other imports (PEP 8). | One fixed order means a reader knows where to find each part. | Reorder: docstring, `__future__`, dunder assignments, imports. | P3, P4 | all |
| STRUCT-008 | A script has no statements at module level other than imports, constants, definitions and the `__main__` guard (Google 3.17). | A script that runs code on import cannot be imported by a test, and its order of effects is hidden. | Move the statements into `main()` or a function it calls. | P1, P5 | S |
| STRUCT-009 | The first line of the file, or the second after a shebang, is `# python-kind: script`, `# python-kind: library` or `# python-kind: test`. The checker never infers the profile (F7). A file with no valid declaration fails here, and only the rules that apply to all profiles are judged on it. | Which rules apply depends on the kind of file, and a declaration lets the file say so instead of the checker guessing. | Add `# python-kind: script`, `library` or `test` as the first line, or the second after a shebang. | P2 | all |
<!-- rules:end STRUCT -->

## 3. Header (HDR rules)

The module docstring is the header, because it is what Python tools read.

<!-- rules:begin HDR -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| HDR-001 | A script's first line is exactly `#!/usr/bin/env python3`. A library or test has no shebang. | The shebang tells a shell which interpreter to use, and `env` finds it on any machine. A library or test is never run directly. | Use `#!/usr/bin/env python3` on line 1 of a script and none elsewhere. | P2, P4 | all |
| HDR-002 | The first statement is a module docstring. A test module is exempt (Google 3.8.2.1). | The docstring is what Python tools and `help()` read, so it is where the file says what it is for. | Add a module docstring as the first statement. | P2, P3 | S, L |
| HDR-003 | The docstring's first line is one sentence ending in a full stop, saying what the file is for. | One sentence lets a reader decide at once whether this is the file they want. | Write one sentence ending in a full stop on the first line. | P3 | all |
| HDR-004 | A script's docstring has `Usage:` and `Exit codes:` sections, in that order after the summary, so that it can serve as the usage message (PEP 257). | The docstring doubles as the usage message, so the usage and the exit codes are written once and cannot drift apart. | Add `Usage:` and `Exit codes:` sections after the summary. | P2, P8 | S |
| HDR-005 | No suppression comments for any tool, in any letter case: `noqa`, `type: ignore`, `pyright: ignore`, `mypy:`, `pylint: disable`, `nosec`, `fmt: off`, `fmt: skip`, `isort: skip`, `pragma: no cover` (A3, F5; matches Bash HDR-005). | A comment that silences a tool lets a defect pass without a trace. | Remove the comment and fix the code it hid. | P1, P4 | all |
<!-- rules:end HDR -->

## 4. Layout (LAY rules)

Bytes and tokens: encoding, line endings, indentation, line length and quotes. A formatter set to a line length of 79 settles the rest.

<!-- rules:begin LAY -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| LAY-001 | The file is UTF-8 with no byte order mark. | A byte order mark or another encoding makes the same bytes read differently, and breaks byte-identical output. | Save the file as UTF-8 with no byte order mark. | P1, P4 | all |
| LAY-002 | Lines end in LF only. | Mixed line endings make diffs noisy and some tools mis-read the file. | Convert the file to LF line endings. | P1, P4 | all |
| LAY-003 | Indentation is spaces only, in steps of four. | Tabs show at different widths, and a mix changes the meaning of a block. | Indent with four spaces. | P1, P4 | all |
| LAY-004 | No trailing whitespace. The file ends with exactly one newline. | Trailing whitespace is invisible noise in a diff, and a missing final newline breaks some tools. | Remove it and end the file with one newline. | P3, P4 | all |
| LAY-005 | No line is longer than 79 characters, including an inline comment on it (B1, PEP 8). A line whose only content is a URL or a single string literal with no whitespace is exempt (Google 3.2). | Long lines are cut off or wrapped by editors and review tools. | Break the line inside brackets. | P3, P4 | all |
| LAY-006 | No comment-only line and no docstring line is longer than 72 characters (B1, PEP 8). A line whose only content is a URL is exempt (Google 3.2). | Prose is read in a narrower measure than code, and PEP 8 sets 72 for it. | Rewrap the comment or docstring. | P3, P4 | all |
| LAY-007 | No bidirectional-override characters anywhere (Trojan Source). No control characters other than tab inside string literals. | Bidirectional-override characters and control characters make code read differently from how it runs (the Trojan Source attack). | Delete the character. | P1, P3 | all |
| LAY-008 | No confusable Unicode characters in strings, comments or names. The checker's own pinned list holds the Cyrillic and Greek letters and the typographic punctuation that look like ASCII. | A character that looks like another, such as a Cyrillic "a", hides what a name or string is. | Replace it with the plain character. | P1, P3 | all |
| LAY-009 | One statement per line: no semicolons, and no body on the same line as `if`, `for`, `while`, `with`, `try`, `def` or `class` (B4). | One statement per line makes each step visible and each line numbered in a traceback. | Put each statement and each block body on its own line. | P3, P5 | all |
| LAY-010 | No backslash line continuation; use parentheses (B3). | A backslash continuation breaks silently when a space follows it. | Put the expression inside parentheses. | P1, P3 | all |
| LAY-011 | Strings use double quotes, except where the string contains a double quote and no single quote. Docstrings and multi-line strings use `"""` (B2). | One quote style means a reader never wonders whether the choice means something. | Use double quotes, or `"""` for a docstring or multi-line string. | P4 | all |
| LAY-012 | A single-element tuple has a trailing comma: `(x,)` (B5). | Without the comma, `(x)` is not a tuple, and the difference is easy to miss. | Write `(x,)`. | P2, P3 | all |
| LAY-013 | No redundant parentheses in `return`, `if`, `while` or `not` (`if (x):`, `return (x)`, `not(x)`), other than for a tuple or a line continuation (Google 3.3). | Parentheses around a condition or return value add noise and suggest the language needs them. | Remove the parentheses. | P3, P5 | all |
<!-- rules:end LAY -->

## 5. Naming (NAME rules)

One case style for each kind of name.

<!-- rules:begin NAME -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| NAME-001 | Functions, methods, variables and parameters are `snake_case`. | One case style for values and functions means a reader can tell the kind of name at a glance. | Rename in `snake_case`. | P4 | all |
| NAME-002 | Classes, type aliases and type variables are `PascalCase`. An exception class ends in `Error`, or `Warning` if it derives from `Warning` (D2). | Classes and types are named in a different case from values, so they stand out. | Rename in `PascalCase`, and end an exception name in `Error`. | P3, P4 | all |
| NAME-003 | Module-level constants (assigned once, never rebound) are `UPPER_CASE`. | A constant in capitals tells the reader it is never rebound. | Rename the constant in `UPPER_CASE`. | P3, P4 | all |
| NAME-004 | No name shadows a builtin (`list`, `id`, `type`, `input`, ...). | A name that hides a builtin makes the builtin unusable in that scope and confuses the reader. | Choose another name, such as `items` for `list`. | P1, P3 | all |
| NAME-005 | No single-letter names, except: `i`, `j` and `k` as loop counters, `e` in `except ... as e`, `f` in `with ... as f`, `_`, and a single capital letter as a type variable (`T`, `K`, `V`). Never `l`, `O` or `I` (D1). | A one-letter name says nothing, and `l`, `O` and `I` look like digits. | Use a name that says what the value is. | P3 | all |
| NAME-006 | The file is not named after a standard-library module (`json.py`, `random.py`), so it cannot shadow one on import. | A file named after a standard-library module can be imported in its place. | Rename the file. | P1 | all |
| NAME-007 | Test functions start `test_`. Test files are named `test_*.py`. | The test runner finds tests by name, so a wrongly named test silently never runs. | Name the function `test_...` and the file `test_*.py`. | P1, P4 | T |
| NAME-008 | The first parameter of a method is `self`, and of a class method is `cls`. | `self` and `cls` are the convention every reader expects. | Name the first parameter `self` or `cls`. | P4 | all |
| NAME-009 | The file name is `lower_with_under.py`: lower-case letters, digits and underscores, with no dashes (Google 3.16). | A dash cannot be imported, and one file-name style keeps imports predictable. | Rename the file in `lower_with_under.py`. | P1, P4 | all |
| NAME-010 | No name of the form `__x__` other than the ones Python defines (Google 3.16). | Names of the form `__x__` are reserved for Python, and a new one may clash with a later version. | Choose a name without the double underscores. | P1, P2 | all |
| NAME-011 | No attribute or method name with a leading double underscore and no trailing one (name mangling) (Google 3.16). | Name mangling rewrites the name and makes testing and subclassing harder. | Use one leading underscore. | P3, P5 | all |
<!-- rules:end NAME -->

## 6. Imports (IMP rules)

Imports are explicit, at the top, grouped and sorted.

<!-- rules:begin IMP -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| IMP-001 | No wildcard imports (`from x import *`). | A wildcard hides where a name comes from and can overwrite another name. | Import each name you use. | P2, P3 | all |
| IMP-002 | Absolute imports only. No relative imports (C2). | A relative import depends on where the file sits and breaks when it is run as a script. | Use the full package name. | P2, P6 | all |
| IMP-003 | All imports at the top of the module, in the place STRUCT-007 gives. None inside functions, classes or `try`. | An import in the middle of a file hides what the file depends on and its cost. | Move the import to the top. | P3, P6 | all |
| IMP-004 | Imports are in two groups, the standard library and then everything else, each sorted by module path ignoring case and separated by one blank line. The standard-library list is the checker's own pinned list, never the running interpreter's. | Fixed groups let a reader see the dependencies at a glance, and a sorted list has one right order. | Group, sort and separate the imports. | P3, P4 | all |
| IMP-005 | One module per `import` statement. `from x import a, b` is allowed (C1). | One module per line gives clean diffs. | Split the statement into one `import` per module. | P3, P4 | all |
| IMP-006 | No banned modules: `pickle`, `marshal`, `shelve`, `telnetlib`, `ftplib`. | These modules run code or move data in ways that are unsafe on input you do not control, or are obsolete. | Use `json` or `sqlite3` for data, and a maintained library for a network protocol. | P1, P7 | all |
| IMP-007 | An `if TYPE_CHECKING:` block holds imports only. | A block only for type checking should hold nothing that runs. | Keep only imports in the block. | P1, P5 | all |
| IMP-008 | A name imported inside `if TYPE_CHECKING:` is used only in annotations. | A name imported only for type checking does not exist at run time. | Use the name only in annotations. | P1 | all |
<!-- rules:end IMP -->

## 7. Typing (TYPE rules)

Presence and form only. Whether the types are right is a correctness judgement, which is out of scope.

<!-- rules:begin TYPE -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| TYPE-001 | Every parameter of every public function and method is annotated, except `self` and `cls`. This includes `*args`, `**kwargs` and keyword-only parameters. A name starting `_` is not public, nor is anything inside a function. The test profile is exempt (decision F8, revised 30 November 2026). | A parameter with no type leaves the reader and a type checker to guess what a public function accepts. | Annotate the parameter. | P2, P3 | S, L |
| TYPE-002 | Every public function and method has a return annotation, including `-> None` on `__init__` of a public class. The test profile is exempt (decision F8, revised). | The return type says what a caller gets. | Add `-> T`, or `-> None`. | P2, P3 | S, L |
| TYPE-003 | No `Any` in the signature of a public function or method (decision F7). | `Any` switches type checking off for everything it touches. | Use the real type, a `Protocol` or a `TypeVar`. | P2 | all |
| TYPE-004 | Built-in generics (`list[int]`), not `typing.List`, `Dict`, `Set`, `FrozenSet`, `Tuple`, `Type` or `Text` (Google 3.19.11). `X \| None`, not `Optional[X]` or `Union`. | One spelling for generic and optional types, as in current Python. | Write `list[int]` and `X \| None`. | P4 | all |
| TYPE-005 | A type alias is declared with the `type` statement (PEP 695) or annotated `TypeAlias`, never a bare assignment. Generics use type-parameter syntax (decision B6). | The `type` statement and `TypeAlias` mark an alias as a type, which a bare assignment does not. | Write `type X = ...` or `X: TypeAlias = ...`. | P2 | all |
| TYPE-006 | No string annotations, except for a name defined later in the same file. | A quoted annotation hides the name from tools that follow imports. | Remove the quotes. | P2, P3 | all |
| TYPE-007 | No `# type:` comments. | A `# type:` comment was the pre-3.6 way and is not read by the interpreter. | Use an annotation. | P4 | all |
| TYPE-008 | No implicit `Optional`: a parameter that defaults to `None` has `\| None` in its annotation. | `x: str = None` says the opposite of what it means. | Write `x: str \| None = None`. | P2 | all |
| TYPE-009 | Generic types are parameterised: `list[str]`, not bare `list`. | A bare `list` says nothing about its contents. | Write `list[str]`. | P2 | all |
<!-- rules:end TYPE -->

## 8. Docstrings (DOC rules)

Presence and shape. Nothing judges whether a docstring says anything useful.

<!-- rules:begin DOC -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| DOC-001 | Every public function, class and method has a docstring. Names starting `_` need none, nor do methods marked `@typing.override` (E3, E4). In the test profile, test modules need none, nor do test classes (a class named `Test...` or derived from a `...TestCase`) and what is defined directly in them, functions named `test...`, and the `unittest` hooks `setUp`, `tearDown`, `setUpClass` and `tearDownClass` (Google 3.8.2.1). | A public name is used by others, who need to know what it does without reading its body. | Add a docstring. | P3 | all |
| DOC-002 | A docstring uses `"""`. Its summary is one sentence ending in a full stop. A one-line docstring closes on the same line (PEP 257). | One form for a docstring lets tools and readers find the summary. | Write the summary as one sentence in `"""` ending in a full stop. | P3, P4 | all |
| DOC-003 | A multi-line docstring has a blank line after the summary, and its closing `"""` is on its own line (PEP 257). | The blank line and the closing quotes on their own line are how tools find the summary and the body. | Add the blank line, and put the closing `"""` on its own line. | P3, P4 | all |
| DOC-004 | Sections use Google form: `Args:`, `Returns:`, `Yields:`, `Raises:`, in that order, each followed by indented entries (E1). | One section form lets tools and readers find arguments, results and errors. | Use `Args:`, `Returns:`, `Yields:` and `Raises:`, in that order. | P3, P4 | all |
| DOC-005 | A generator's docstring has `Yields:`, not `Returns:`. | A generator yields, so its docstring should say what it yields. | Write `Yields:`. | P2, P3 | all |
| DOC-006 | `Args:` names exactly the function's parameters, in order, with `*args` and `**kwargs` written so. Not `self` or `cls` (Google 3.8.3). | An argument that is not described, or one that no longer exists, misleads the reader. | List each parameter by name in `Args:`, in order. | P2, P3 | all |
| DOC-007 | A function with a `return` that gives a value, or a `yield`, has `Returns:` or `Yields:` (Google 3.8.3). | A caller needs to know what comes back. | Add `Returns:` or `Yields:`. | P2, P3 | all |
| DOC-008 | A class with public instance attributes set in `__init__` has an `Attributes:` section naming them. Properties are not listed (Google 3.8.4). | The public attributes of a class are part of how it is used. | Add an `Attributes:` section. | P2, P3 | all |
<!-- rules:end DOC -->

## 9. Comments (CMT rules)

Nothing judges whether a comment says something useful.

<!-- rules:begin CMT -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| CMT-001 | No commented-out code. A comment is code when its text parses as an assignment (including `+=` and an annotated assignment with a value), as a call `name(...)` with its brackets, or as a `def`, `class`, `if`, `for` or `while` header ending in `:`. | Commented-out code is dead text that no test checks and that confuses the reader. Version control keeps old code. | Delete it. | P3, P5 | all |
| CMT-002 | `TODO`, `FIXME` and `XXX` take the form `# TODO(ABC-123): text`, naming a ticket and never a person (E7). | A to-do with no ticket is never found again, and one naming a person goes stale. | Write `# TODO(ABC-123): text`. | P3, P8 | all |
| CMT-003 | No `# -*- coding` line, since LAY-001 fixes the encoding. | The encoding is fixed by LAY-001, so the line says nothing. | Delete the line. | P5 | all |
| CMT-004 | A comment starts with `# `. An inline comment has at least two spaces before the hash (PEP 8). | One comment form is easier to read. | Start with `# `, and put two spaces before an inline `#`. | P3, P4 | all |
<!-- rules:end CMT -->

## 10. Functions (FUNC rules)

Size, complexity and shape of a function.

<!-- rules:begin FUNC -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| FUNC-001 | Cyclomatic complexity is at most 8 (G1, Repository decision 003). | Each branch is another path a reader and a test must follow. Complexity above 8 is where both stop being reliable (Repository decision 003). | Split the function, or replace the branches with a table or `match`. | P5, P3 | all |
| FUNC-002 | A function is at most 40 lines, from its `def` line to its last line (G3, revised). | A function that does not fit on a screen does more than one job. | Split it into named steps. | P3, P5 | all |
| FUNC-003 | At most 5 parameters, not counting `self` and `cls`. More go after `*` as keyword-only (G4). | A long parameter list is easy to call in the wrong order. | Group related values in a dataclass, or put the rest after `*` as keyword-only. | P3, P5 | all |
| FUNC-004 | Block nesting depth is at most 3 (`if`, `for`, `while`, `with`, `try`, `match`) (G5). | Deep nesting hides which condition a line belongs to. | Return early, or move the inner block into a function. | P3, P5 | all |
| FUNC-005 | No mutable defaults (`[]`, `{}`, `set()`) and no call as a default. | A default is built once, so a list or a call is shared by every call of the function. | Default to `None` and build the value in the body. | P1 | all |
| FUNC-006 | A function is defined inside another only if it reads a local of the enclosing function other than `self` or `cls` (decision F2). | A nested function that uses nothing from its parent only hides itself. | Move it to module level, with a leading `_` if it is private. | P3, P5 | all |
| FUNC-007 | No lambda assigned to a name; use `def`. | A named `def` shows in tracebacks and takes a docstring, and a lambda does not. | Write a `def`. | P3, P8 | all |
| FUNC-008 | At most 4 `return` statements (G6). | Many exits make a function hard to follow. | Collect the result in one variable, or split the function. | P3, P5 | all |
| FUNC-009 | A boolean parameter is keyword-only. | `f(True)` says nothing at the call site. | Put the parameter after `*`. | P2, P3 | L |
| FUNC-010 | No `functools.reduce`. | `reduce` is harder to read than the loop or the built-in it replaces. | Use `sum`, `min`, `max`, `any`, `all`, or a loop. | P5 | all |
| FUNC-011 | Either every `return` in a function returns a value, or none does (decision F5, PEP 8). | A function that returns a value on one path and nothing on another gives `None` by accident. | Return a value on every path, or on none. | P1, P2 | all |
<!-- rules:end FUNC -->

## 11. Classes (CLS rules)

Only what one file shows. A hierarchy that crosses files is out of scope.

<!-- rules:begin CLS -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| CLS-001 | At most 15 methods and 10 public attributes per class (G8). | A large class has more than one job. | Split it into smaller classes. | P3, P5 | all |
| CLS-002 | Inheritance depth within the file is at most 2. | Deep inheritance spreads behaviour over many classes. | Compose with an attribute instead. | P5 | all |
| CLS-003 | No mutable class attributes (`[]`, `{}`, `set()`), except a dataclass `field(default_factory=...)`. | A class attribute is shared by every instance, so a list changed in one shows in all. | Create the list in `__init__`, or use `field(default_factory=...)`. | P1 | all |
| CLS-004 | Zero-argument `super()`. | The two-argument `super` repeats the class name and breaks when it is renamed. | Write `super()`. | P4, P5 | all |
| CLS-005 | A class that defines `__eq__` also defines `__hash__` or sets it to `None`. | A class that defines equality and not hashing is unhashable by accident, and the reverse is wrong. | Define `__hash__`, or set it to `None`. | P1, P2 | all |
| CLS-006 | No Java-style accessors: a method `get_x(self)` that only returns `self._x`, or `set_x` that only assigns it. Use an attribute or `@property`. | A getter and setter that only move a value add code and no protection. | Use a public attribute, or `@property`. | P5 | all |
| CLS-007 | No `@staticmethod`. A method that uses neither `self` nor `cls` becomes a module function (decision F3). | A method that uses neither `self` nor `cls` is a function that has been put in the wrong place. | Move it to module level. | P5 | all |
| CLS-008 | No `__del__`. | `__del__` runs at a time nobody controls, and not at all at exit. | Use a context manager. | P1 | all |
| CLS-009 | Abstract bases use `abc.ABC` and `@abstractmethod`, or `typing.Protocol`. No `raise NotImplementedError` as a signal. | An abstract base states its contract and fails at construction when it is not met. | Use `ABC` and `@abstractmethod`, or `Protocol`. | P1, P2 | all |
| CLS-010 | No multiple inheritance, except from `Protocol`, `ABC` or a mixin class named `*Mixin`. | Multiple inheritance makes the lookup order hard to see. | Use one base, and compose the rest. | P5 | all |
| CLS-011 | A class that defines one of `__lt__`, `__le__`, `__gt__`, `__ge__` defines all four, or is decorated with `functools.total_ordering` (decision F6, PEP 8). | A class with one comparison method and not the others behaves in surprising ways. | Define all four, or use `functools.total_ordering`. | P1, P2 | all |
<!-- rules:end CLS -->

## 12. Data shapes (DATA rules)

Use a named record where the shape calls for one.

<!-- rules:begin DATA -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| DATA-001 | `typing.NamedTuple`, not `collections.namedtuple`. | `NamedTuple` gives named fields with types. | Use `typing.NamedTuple`. | P2, P4 | all |
| DATA-002 | A class whose only method is `__init__`, which only assigns its parameters to `self`, is a `@dataclass`. | A class that only copies its arguments is a data record, and a dataclass says so in one line. | Write a `@dataclass`. | P5 | all |
| DATA-003 | A function returns a tuple literal of at most 3 elements. More is a `NamedTuple` or dataclass. | A long tuple is read by position, and the reader must remember what each position means. | Return a `NamedTuple` or a dataclass. | P2, P3 | all |
| DATA-006 | No mutable dataclass field defaults; use `field(default_factory=...)`. | A default list or dict in a dataclass is shared, and Python rejects it only for some types. | Use `field(default_factory=list)`. | P1 | all |
<!-- rules:end DATA -->

## 13. Control flow (FLOW rules)

Loops, comprehensions, `match`, branches and `with`.

<!-- rules:begin FLOW -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| FLOW-001 | A comprehension has one `for` clause and at most one `if` (decision F1, Google 2.7). | A comprehension with several clauses is harder to read than the loops it replaces. | Use one `for` and at most one `if`, or write a loop. | P3, P5 | all |
| FLOW-002 | No comprehension used for its side effects (an expression statement that is a comprehension). | A comprehension builds a list that is thrown away. | Write a `for` loop. | P3, P5 | all |
| FLOW-003 | A `for` loop whose body only appends to a list, optionally under one `if`, is a comprehension. | A loop that only appends is a comprehension in long form. | Write the comprehension. | P5 | all |
| FLOW-004 | An `if`/`elif` chain of 4 or more branches comparing the same name to literals, or testing it with `isinstance`, is a `match`. | A long `if`/`elif` chain on one value is a `match` in long form. | Write a `match`, ending in `case _:`. | P3, P5 | all |
| FLOW-005 | A `match` ends with `case _:`. | A `match` with no default silently does nothing for a value nobody expected. | Add `case _:` with a `raise` or the safe default. | P1 | all |
| FLOW-006 | No `else` after a branch that ends in `return`, `raise`, `break` or `continue`. | `else` after a branch that has already left is extra nesting. | Remove the `else` and dedent its body. | P3, P5 | all |
| FLOW-007 | No `for ... else` and no `while ... else`. | `else` on a loop reads as if it were the `else` of an `if`, and few readers know its meaning. | Use a flag, or move the loop into a function that returns. | P3, P5 | all |
| FLOW-008 | No `while True` without a `break` in its body. | A `while True` with no `break` or `return` is a loop that never ends. | Add the exit, or test the condition in the `while`. | P1 | all |
| FLOW-009 | No `global` and no `nonlocal`. | Writing a global from a function makes the order of calls matter. | Pass the value in and return the result. For a value built once on first use, decorate the function with `functools.cache`. | P1, P5 | all |
| FLOW-010 | No expression statement with no effect (a bare name, attribute, literal or comparison). | A statement with no effect is a mistake, such as a comparison written for an assignment. | Remove it, or write the intended statement. | P1 | all |
| FLOW-011 | No `if` whose only statement is another `if` with no `else`; join the conditions with `and`. | Two nested `if` statements with no `else` say `and` in a longer way. | Join the conditions with `and`. | P5 | all |
| FLOW-012 | `if c: return True` followed by `return False` (or the reverse) is `return c` or `return not c`. | `if c: return True` then `return False` is `return c`. | Return the condition. | P5 | all |
| FLOW-013 | A `with` whose only statement is another `with` is one `with` with both contexts. | Two nested `with` statements with nothing between them are one. | Write one `with a, b:`. | P5 | all |
| FLOW-014 | No `return` or `return None` as the last statement of a function that returns nothing. | A function falls off its end and returns `None` without being told to. | Remove the `return`. | P5 | all |
| FLOW-015 | `zip` passes `strict=`. | `zip` stops at the shortest input and drops the rest without a word. | Pass `strict=True`. | P1, P2 | all |
<!-- rules:end FLOW -->

## 14. Idioms (IDIOM rules)

A closed list of non-idiomatic shapes. Each has one fix.

<!-- rules:begin IDIOM -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| IDIOM-001 | Do not write `for i in range(len(x))`. | The index is not needed, and `range(len(x))` is the long way. | Use `enumerate(x)`. | P5 | all |
| IDIOM-002 | Do not write `%` or `.format()` string formatting. | An f-string is the one formatting form that shows the value where it is used. | Write an f-string. | P3, P4 | all |
| IDIOM-003 | Do not write `os.path` functions. | `pathlib` has one object for a path, in place of many string functions. | Use `pathlib.Path`. | P4, P5 | all |
| IDIOM-004 | Do not write `== None`, `!= None`, `== True`, `== False`, `is True`, `is False`. | `None`, `True` and `False` are singletons, and `==` can be overridden. | Write `is None`, `is not None`, or the value itself. | P1, P2 | all |
| IDIOM-005 | Do not write `type(x) == T`. | `type(x) == T` fails for a subclass. | Write `isinstance(x, T)`. | P1 | all |
| IDIOM-006 | Do not write `map` or `filter` with a lambda. | A lambda inside `map` or `filter` is harder to read than the comprehension. | Write a comprehension. | P3, P5 | all |
| IDIOM-007 | Do not write `dict.keys()` in a membership test or loop. | `in d.keys()` builds a view for no gain. | Test the dict itself. | P5 | all |
| IDIOM-008 | Do not write `if k in d:` then `d[k]`, else a default. | Two lookups do what `get` does in one. | Use `d.get(k, default)`. | P5 | all |
| IDIOM-009 | Do not open a file, socket, lock or connection outside `with`. | A resource that is not closed on every path leaks. | Open it in a `with`. | P1 | all |
| IDIOM-010 | Do not write `datetime.utcnow()`, or `datetime.now()` with no `tz`. | A naive time has no zone, and `utcnow` is deprecated. | Write `datetime.now(UTC)`. | P1, P2 | all |
| IDIOM-011 | Do not write `a < b and b < c`. | A chained comparison says it in one expression. | Write `a < b < c`. | P5 | all |
| IDIOM-012 | Do not write `not x is None`, `not x in y`. | `not x is None` reads as `(not x) is None` to a careless eye. | Write `x is not None` or `x not in y`. | P3 | all |
| IDIOM-013 | Do not compare a slice to a string (`s[:3] == "abc"`). | A slice and a comparison build a string to test its start. | Use `startswith` or `endswith`. | P5 | all |
| IDIOM-014 | Do not write `is` or `is not` with a literal other than `None`, `True` or `False`. | `is` on a literal tests identity, and gives a result that depends on the implementation. | Use `==`. | P1 | all |
| IDIOM-015 | Do not write `str()` or `repr()` inside an f-string field. | `str(x)` inside an f-string field repeats a conversion the f-string has. | Write `{x!s}` or `{x!r}`. | P5 | all |
| IDIOM-016 | Do not write `dict()`, `list()` or `tuple()` with no arguments. | `dict()` with no arguments is the long way to write `{}`. | Write `{}`, `[]` or `()`. | P4, P5 | all |
| IDIOM-017 | Do not write `for x in f.readlines()`. | `readlines()` reads the whole file into memory before the loop starts. | Write `for line in f`. | P5 | all |
<!-- rules:end IDIOM -->

## 15. Magic values (NUM rules)

Unnamed numbers and repeated strings.

<!-- rules:begin NUM -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| NUM-001 | A numeric literal other than `0`, `1`, `-1` and `2` appears only on the right-hand side of a module-level `UPPER_CASE` assignment, as an `Enum` or `NamedTuple` field value, as a parameter default, or as a slice bound (G9). | A number in the middle of the code has no name, so the reader cannot tell what it means or where else it applies. | Assign it to an `UPPER_CASE` constant at module level. | P2, P3 | S, L |
| NUM-002 | The same string literal, other than the empty string and docstrings, appears at most twice in a file; more becomes a constant (G10). | A string written three times must be changed three times. | Assign it to a constant. | P4, P5 | S, L |
<!-- rules:end NUM -->

## 16. Regular expressions (RE rules)

Pattern form, placement and validity.

<!-- rules:begin RE -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| RE-001 | A pattern passed to `re` is a string literal or a module-level constant, never built at run time. A call in the body of a `try` whose handler catches `re.error` is exempt: it tests whether a pattern compiles, and does not use it. | A pattern built at run time cannot be read or checked in advance, and is an injection risk. Code that catches `re.error` is checking a pattern, not using it, so the pattern may come from outside. | Write the pattern as a literal or a module-level constant. | P1, P7 | all |
| RE-002 | A pattern literal is a raw string. | In a normal string a backslash is an escape, so the pattern means something else. | Write `r"..."`. | P1, P2 | all |
| RE-003 | A pattern used in a function is compiled once at module level with `re.compile`. A call in the body of a `try` whose handler catches `re.error` is exempt, as in RE-001. | Compiling in a function repeats the work on every call. Code that catches `re.error` is checking a pattern, not using it, so the pattern may come from outside. | Compile once at module level. | P3, P5 | S, L |
| RE-004 | The pattern compiles. The checker calls `re.compile` on the literal, treating the pattern as data, not code (A4; recorded in decision 002 under F9 and AC12). | A pattern that does not compile fails at run time, and only on the path that uses it. | Correct the pattern. | P1 | all |
| RE-005 | A pattern longer than 40 characters uses `re.VERBOSE` (G11). | A long pattern on one line cannot be read. | Use `re.VERBOSE` and lay the pattern out with comments. | P3 | all |
| RE-006 | No nested unbounded quantifiers (`(a+)+`, `(a*)*`, `(.*)*`), from a small fixed list of catastrophic shapes. | A nested unbounded quantifier can take exponential time on a crafted input. | Rewrite the pattern without the nesting. | P1 | all |
<!-- rules:end RE -->

## 17. Exceptions (ERR rules)

Raising, catching, `finally` and exit.

<!-- rules:begin ERR -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| ERR-001 | No bare `except:` (decision F4). | A bare `except:` catches `KeyboardInterrupt` and `SystemExit` too. | Name the exception. | P1, P2 | all |
| ERR-002 | `except Exception` or `except BaseException` only if the handler re-raises. | A broad catch in a library hides a failure from the caller. | Catch the specific exception, or re-raise. | P1 | L |
| ERR-003 | No handler whose body is only `pass`, `...` or `continue`. | An empty handler discards the error and leaves no trace. | Handle it, log it or re-raise it. | P1, P8 | all |
| ERR-004 | A `raise` inside a handler uses `from`, naming the caught exception or `None`. | `from` keeps the cause in the traceback, and `from None` says it was left out on purpose. | Write `raise New(...) from exc`, or `from None`. | P2, P8 | all |
| ERR-005 | No `return`, `break` or `continue` in `finally`. | A `return` in `finally` swallows the exception in flight. | Move it out of `finally`. | P1 | all |
| ERR-006 | A `try` body has at most 5 statements (G7). | A long `try` body does not say which statement may raise. | Keep only the statement that can raise. | P3 | all |
| ERR-007 | Custom exceptions derive from `Exception` or a subclass, never `BaseException`. | `BaseException` is for the interpreter's own signals. | Derive from `Exception`. | P1 | all |
| ERR-008 | `sys.exit` and `raise SystemExit` appear only in `main()` or the `__main__` block. | An exit buried in a helper cannot be tested or reused. | Raise an exception, and let `main()` exit. | P1, P3 | all |
| ERR-009 | No `assert` outside tests, because `python -O` removes it. | `python -O` removes every `assert`. | Raise an exception. | P1 | S, L |
| ERR-010 | Never raise `Exception` or `BaseException` itself; raise a specific class. | A caller cannot catch `Exception` without catching everything. | Raise a specific class. | P1, P2 | all |
| ERR-011 | No exception constructed and not raised (an expression statement that only calls an exception class). | An exception that is built and not raised does nothing. | Add `raise`. | P1 | all |
| ERR-012 | No comparison of `.errno`; catch the `OSError` subclass instead (PEP 8). | `errno` comparisons are the old way, and the subclasses say it better. | Catch `FileNotFoundError` or the other subclass. | P3, P5 | all |
<!-- rules:end ERR -->

## 18. Logging and output (LOG rules)

Logger form, `print` and log call arguments.

<!-- rules:begin LOG -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| LOG-001 | A module that logs has `logger = logging.getLogger(__name__)` at module level. | One named logger per module says where each record came from. | Write `logger = logging.getLogger(__name__)`. | P8 | S, L |
| LOG-002 | No calls on the root logger (`logging.info(...)`). | The root logger has no module name. | Use the module logger. | P8 | S, L |
| LOG-003 | Log calls pass arguments lazily (`logger.info("x %s", v)`), never as an f-string or by concatenation. | An f-string builds the message even when the level is off, and defeats grouping of records. | Pass the values as arguments. | P8 | all |
| LOG-004 | `logging.basicConfig` and handler setup appear only in `main()`. | A library that sets up logging overrides the caller's choice. | Set up logging once, in `main()`. | P7, P8 | S |
| LOG-005 | No `print` in a library. | A library that prints writes to a stream the caller owns. | Use the logger. | P8 | L |
| LOG-006 | `logger.exception` only inside an `except` block. An `except` that logs and does not re-raise uses `logger.exception`. | `exception` records the traceback, and only makes sense in a handler. | Use `logger.exception` in the handler, and `logger.error` elsewhere. | P8 | all |
<!-- rules:end LOG -->

## 19. Dynamism (DYN rules)

Banning code built or changed at run time is what makes the scope and import rules sound.

<!-- rules:begin DYN -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| DYN-001 | No `eval`, `exec` or `compile`. | Code built from a string cannot be read, checked or tested in advance. | Write the code, or use a table of functions. | P1, P5 | all |
| DYN-002 | No `__import__` and no `importlib.import_module`. | A module chosen at run time cannot be seen by a reader or a tool. | Import it at the top by name. | P2, P6 | all |
| DYN-003 | `getattr`, `setattr`, `hasattr` and `delattr` only with a string literal name. | A name built at run time cannot be searched for. | Write a literal name, or a dict of values. | P2, P3 | all |
| DYN-004 | No assignment to an attribute of an imported module or class (monkeypatching), except in tests. | A module changed from outside means every other user sees the change. | Wrap the object or pass it in. In a test, use `monkeypatch`. | P1, P6 | S, L |
| DYN-005 | No `globals()`, `locals()` or `vars()`. | These return the whole namespace, and writing to it changes names invisibly. | Use a dict you built. | P2 | all |
| DYN-006 | No metaclasses other than `abc.ABCMeta`, and no `__init_subclass__`. | A metaclass changes how every class built from it behaves, out of sight. | Use a class decorator or composition. | P5 | all |
| DYN-007 | No change to `sys.path`, `sys.meta_path` or `sys.modules`, and no `sys._getframe` (Google 2.3, 2.19). | A change to the import path or the module table changes what every later import means. | Declare the dependency, and install it. | P6 | all |
| DYN-008 | No `__get__`, `__set__`, `__delete__` or `__set_name__` defined in a class (Google 2.13). | A descriptor is a hidden hook on every access. | Use `@property`. | P5 | all |
<!-- rules:end DYN -->

## 20. Input and output (IO rules)

Files, processes and network calls.

<!-- rules:begin IO -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| IO-001 | `open`, `Path.open`, `read_text` and `write_text` pass `encoding=` in text mode. | The default encoding depends on the machine. | Pass `encoding="utf-8"`. | P1, P2 | all |
| IO-002 | `subprocess` calls take a list, never `shell=True`. | A shell turns data into commands. | Pass a list of arguments. | P1, P7 | all |
| IO-003 | `subprocess.run` passes `check=` and `timeout=`. | Without `check` a failed command is ignored, and without `timeout` a hung one blocks for ever. | Pass `check=True` and `timeout=`. | P1 | all |
| IO-004 | No `os.system`, `os.popen` or `os.exec*`. | These run a shell, or replace the process, with no control over the result. | Use `subprocess.run` with a list. | P1, P5 | all |
| IO-005 | Network calls from a closed list (`urllib.request.urlopen`, `socket.create_connection`, `requests.*`, `httpx.*`) pass `timeout=`. | A call with no timeout can wait for ever. | Pass `timeout=`. | P1 | all |
| IO-006 | No `input()` in a library. | A library that waits on the keyboard cannot be called by a program. | Take the value as a parameter. | P5 | L |
<!-- rules:end IO -->

## 21. Security (SEC rules)

Known hazardous calls, arguments and literals. The checker judges how the code is written, not whether it is secure.

<!-- rules:begin SEC -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| SEC-001 | No `verify=False` and no unverified SSL contexts. | Switching verification off removes the protection TLS gives. | Remove the argument, and fix the certificate. | P1, P7 | all |
| SEC-002 | No `hashlib.md5` or `sha1` unless `usedforsecurity=False`. | MD5 and SHA-1 are broken for security use. | Use `hashlib.sha256`, or pass `usedforsecurity=False` for a checksum. | P1 | all |
| SEC-003 | No `tempfile.mktemp`. | `mktemp` returns a name that another process can take before you open it. | Use `tempfile.mkstemp` or `NamedTemporaryFile`. | P1 | all |
| SEC-005 | No `yaml.load` without `Loader=SafeLoader`; use `yaml.safe_load`. | `yaml.load` can build any object, and so run code. | Use `yaml.safe_load`. | P1 | all |
| SEC-006 | No string literal, other than the empty string, assigned to a sensitive name: one with a `_`-separated part PASSWORD, PASSWD, SECRET, TOKEN, KEY, CREDENTIAL, CREDENTIALS or PRIVATE, in any letter case. A name whose last part is FILE, PATH, DIR, SHA256, SHA512, CHECKSUM or DIGEST is not sensitive. | A secret in source is in version control and in every copy. | Read it from the environment, in the one place the script reads its inputs. | P7 | S, L |
| SEC-007 | No call of a parsing function of `xml.etree`, `xml.dom` or `xml.sax` (`parse`, `fromstring`, `XML`, `iterparse`, `parseString`). Building or writing XML is allowed. | Parsing untrusted XML can be used for entity expansion attacks. | Read the data in another format such as JSON, or use a parser hardened against untrusted input. | P1 | all |
| SEC-008 | No `breakpoint()`, and no import of `pdb` or `ipdb`. | A debugger left in stops the program in production. | Remove it. | P1 | all |
| SEC-009 | No SQL built by string formatting: an f-string, `%`, `.format()` or `+` whose literal part starts with `SELECT`, `INSERT`, `UPDATE`, `DELETE` or `WITH` passed to `execute`. | A query built by text is open to injection. | Pass the values as parameters. | P1, P7 | all |
| SEC-010 | No `"0.0.0.0"` literal. | `0.0.0.0` binds to every interface. | Bind to `127.0.0.1`, or take the address as an input. | P1, P7 | all |
| SEC-011 | No literal path under `/tmp` or `/var/tmp`; use `tempfile`. A bare `/tmp` or `/var/tmp` listed in a module-level tuple, list or set that is assigned whole to a name is data and is allowed. | A fixed name under `/tmp` can be taken by another user. | Use `tempfile`. | P1 | all |
<!-- rules:end SEC -->

## 22. Scope (SCOPE rules)

Unused, undefined and redefined names.

<!-- rules:begin SCOPE -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| SCOPE-001 | No unused imports. An import named in `__all__` counts as used. | An unused import costs start-up time and misleads the reader. | Remove it. | P3, P5 | all |
| SCOPE-002 | No unused local variables. `_` and names starting `_` are exempt. | An unused local is a value computed for nothing, or a name typed wrongly. | Remove it, or name it `_`. | P1, P3 | all |
| SCOPE-003 | No undefined names: every name read is bound in the file, is a builtin, or is imported. | A name that is not defined raises `NameError` when that line runs. | Define or import the name. | P1 | all |
| SCOPE-004 | No name redefined in the same scope before it is used. | A name defined twice in a scope means the first is lost. | Remove one, or rename. | P1 | all |
| SCOPE-005 | No closure in a loop that captures the loop variable by reference. | A closure made in a loop sees the last value of the loop variable. | Bind the value with a default argument or `functools.partial`. | P1 | all |
| SCOPE-007 | A `for` target is not reassigned in the loop body. | Changing the target inside its own loop is confusing. | Use another name. | P1, P3 | all |
| SCOPE-008 | A loop variable that the body does not use is named `_`. | A loop variable that is never used says nothing to the reader. | Name it `_`. | P3 | all |
<!-- rules:end SCOPE -->

## 23. Waste (PERF rules)

Real performance is never judged. These shapes are always slower and no clearer.

<!-- rules:begin PERF -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| PERF-001 | Do not write `sorted(x)[0]`, `sorted(x)[-1]`. | Sorting all the items to read one is slower and says less. | Use `min` or `max`. | P5 | all |
| PERF-002 | Do not write `x in [a, b, c]` with literal members. | A list literal is built before the test, and a tuple or set is not. | Write a tuple or a set. | P5 | all |
| PERF-003 | Do not write `len(x) == 0`, `len(x) > 0`, `if len(x):` as a condition. | `len(x) == 0` says in three parts what `not x` says in one. | Write `not x` or `x`. | P5 | all |
| PERF-004 | Do not write `any([...])`, `all([...])`. | A list is built in full before `any` or `all` can stop. | Pass a generator. | P5 | all |
| PERF-005 | Do not write `list(...)` around a comprehension, or `list(x)` in `for ... in`. | `list` around a comprehension builds the list twice. | Write the comprehension, or loop over `x`. | P5 | all |
| PERF-006 | Do not use string `+=` in a loop. | A string is copied at each `+=`, so a long loop is quadratic. | Collect the parts in a list and `"".join` them. | P5 | all |
<!-- rules:end PERF -->

## 24. Tests (TEST rules)

Test-only shapes.

<!-- rules:begin TEST -->
| ID | Rule | Why | How to fix | Principle | Profiles |
| --- | --- | --- | --- | --- | --- |
| TEST-001 | `pytest.raises` names a specific exception class, not `Exception`, and passes `match=`. | A test that expects `Exception` passes for the wrong error. | Name the exception class and pass `match=`. | P1, P2 | T |
<!-- rules:end TEST -->

## Open questions

None. Jon approved the standard on 30 November 2026, and every question raised while drafting is settled. The decisions are in `python/docs/design/python-standard-decisions.md`: STRUCT-002 names the three newer forms; IMP-004 has two groups; CMT-001 is narrowed; SEC-006 matches whole name parts; the file declares its profile (STRUCT-009); there is no run-log rule for scripts in version 1; and IMP-003, IDIOM-003, FLOW-009 and ERR-009 stand as drafted (recommended on the evidence there, and confirmed by the approval). P8 is served by only 11 rules, P6 by 5 and P7 by 8 (see the table below), and will be revisited with a real script as evidence.

## Principles

Each rule is grounded in one or more of the eight principles. The count is the number of rules that cite the principle.

| Principle | Rules |
| --- | --- |
| P1 | 72 |
| P2 | 40 |
| P3 | 67 |
| P4 | 31 |
| P5 | 60 |
| P6 | 5 |
| P7 | 8 |
| P8 | 11 |

- **P1:** Fail predictably.
- **P2:** Explicit over implicit.
- **P3:** Readable by the next person.
- **P4:** Consistent across the codebase.
- **P5:** Simple over clever.
- **P6:** Local and self-contained.
- **P7:** Separate configuration from code.
- **P8:** Observable.

## Dropped rule IDs

The proxy test (`python/docs/design/python-standard-proxy-test.md`) removed four draft rules. Their IDs are left as gaps and are not reused: DATA-004, DATA-005, SEC-004 and SCOPE-006.

## Version history

- **Version 1** (30 November 2026): the initial standard, 189 rules in 23 families, drawn from the design documents in `python/docs/design/` and approved by Jon the same day. The decisions behind it are in `python/docs/design/python-standard-decisions.md` and `python/docs/decisions/`. IMP-003, IDIOM-003, FLOW-009 and ERR-009 were recommended on the evidence of the house checkers and are confirmed by this approval. LAY-008 was reworded the same day, at Jon's approval, so that it names the checker's own pinned list and not another tool's (Python decision 006).

- **Version 2** (7 December 2026): rules amended, each approved by Jon, and no rule added or removed (189 rules).
  - **RE-001 and RE-003** (amended 1 December 2026): a call in the body of a `try` whose handler catches `re.error` is exempt, because it tests whether a pattern compiles and does not use it.
  - **SEC-011** (amended 5 December 2026): a bare `/tmp` or `/var/tmp` listed in a module-level tuple, list or set that is assigned whole to a name is data and is allowed.
  - **DOC-001** (amended 7 December 2026): the text now says what the checker already did in the test profile. Test classes and what is defined directly in them, functions named `test...` and the `unittest` hooks need no docstring, and not only test modules, test classes and `test_` functions.
  - **STRUCT-001, RE-004, IDIOM-009, IDIOM-013 and PERF-006** (reworded 7 December 2026): STRUCT-001's fix says the error is reported at 1:1 and how to find the line; RE-004 cites decision 002; the other three no longer begin "Do not write A…". No behaviour changes.
