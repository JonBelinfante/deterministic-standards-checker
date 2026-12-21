# Python standard: draft rule families

Status: draft 2, 29 November 2026. This draft applies Jon's decisions of 29 November 2026 (`python-standard-decisions.md`) and the comparison with ruff, the Google guide, PEP 8 and PEP 257 (`python-standard-comparison.md`). The rule texts are not yet approved as the standard. IDs may still change.

## Ground rules for every rule

A rule is admitted only if all four hold. There are no waivers and no warning tier, so a rule with common legitimate exceptions is narrowed until it has none, or dropped.

1. **Decidable from one file.** Its tree (`ast`), its tokens (`tokenize`) or its bytes settle it. Nothing is run, imported or followed.
2. **A bright line.** A fixed number, a named shape or a closed list.
3. **One named fix.** The finding says what to write instead.
4. **No common legitimate use** of the thing it forbids.

**Baseline (A1).** The files judged are Python 3.12. The Python checker runs on Python 3.12 or later, and its output is identical on 3.12, 3.13 and 3.14. The other three checkers stay at Python 3.9 or later.

**Profiles (A2, revised 30 November 2026).** The file declares its profile (STRUCT-009): `script`, `library` or `test`. The checker never infers it (F7). The Profiles column says where a rule applies: S, L, T, or all.

**Layout (A6).** A formatter owns blank lines, spacing, alignment, operator line breaks and bracket placement. The checker judges only what the verdict needs or a formatter does not settle. A formatter used with this standard must be set to a line length of 79 (B1).

**Thresholds.** Every number is fixed in the checker (group G).

**Citations.** Letters and numbers such as A1, B1 or F8 refer to the decisions in `python-standard-decisions.md`. "Decision F4" is a decision. A bare F4 or F5 is a PRD requirement. There is no configuration, as in Compose and Dockerfile.

**Proxy rules (A5).** A proxy rule detects a recognisable form of a weaker choice, and is kept only if it flags no acceptable code. The nine proxies were tested on 30 November 2026 (`python-standard-proxy-test.md`): five stay, one is narrowed and four are dropped.

## Summary

| # | Family | Prefix | Judges | Source |
| --- | --- | --- | --- | --- |
| 1 | Structure | STRUCT | Parse, baseline syntax, entry point, module layout, file size | tree |
| 2 | Header | HDR | Shebang, module docstring sections, suppression comments | tokens, tree |
| 3 | Layout | LAY | Encoding, line endings, indentation, whitespace, line length, statements per line, quotes | bytes, tokens |
| 4 | Naming | NAME | PEP 8 case styles, shadowing, reserved file names | tree |
| 5 | Imports | IMP | Form, order, placement, banned modules | tree |
| 6 | Typing | TYPE | Annotations present, modern typing syntax | tree |
| 7 | Docstrings | DOC | Presence and shape | tree |
| 8 | Comments | CMT | Commented-out code, TODO form, comment form | tokens |
| 9 | Functions | FUNC | Complexity, size, parameters, nesting, defaults, returns | tree |
| 10 | Classes | CLS | Object-oriented structure within one file | tree |
| 11 | Data shapes | DATA | NamedTuple, dataclass, enum where the shape calls for one | tree |
| 12 | Control flow | FLOW | Loops, comprehensions, `match`, branches, `with` | tree |
| 13 | Idioms | IDIOM | A closed list of non-idiomatic shapes with a named fix | tree |
| 14 | Magic values | NUM | Unnamed numbers and repeated strings | tree |
| 15 | Regular expressions | RE | Pattern form, placement, validity | tree |
| 16 | Exceptions | ERR | Raising, catching, `finally`, exit | tree |
| 17 | Logging and output | LOG | Logger form, `print`, log call arguments | tree |
| 18 | Dynamism | DYN | Code built or changed at run time | tree |
| 19 | Input and output | IO | Files, processes, network calls | tree |
| 20 | Security | SEC | Known hazardous calls, arguments and literals | tree |
| 21 | Scope | SCOPE | Unused, undefined and redefined names | tree (the checker's own walk, never `symtable`) |
| 22 | Waste | PERF | A closed list of wasteful shapes | tree |
| 23 | Tests | TEST | Test-only shapes | tree |

## 1. Structure (STRUCT)

| ID | Draft rule | Profiles |
| --- | --- | --- |
| STRUCT-001 | The file parses as Python 3.12. A file that does not parse fails here and gets no other findings (F4). | all |
| STRUCT-002 | No syntax newer than 3.12, judged identically on every supported interpreter. The checker rejects three forms by name, found from the tokens and the tree: type-parameter defaults (`def f[T=int]()`), template strings (`t"..."`) and `except A, B:` without parentheses. | all |
| STRUCT-003 | A script has one `main()` function and ends with `if __name__ == "__main__":` calling `sys.exit(main())` or `raise SystemExit(main())`. | S |
| STRUCT-004 | A library or test has no `if __name__ == "__main__":` block, and no statements at module level other than imports, constants, definitions and `__all__`. | L, T |
| STRUCT-005 | The file is at most 500 lines (G2). | all |
| STRUCT-006 | A library declares `__all__` as a literal list or tuple of strings, each naming a definition in the file (C4). | L |
| STRUCT-007 | Module order: docstring, then `from __future__` imports, then dunder assignments (`__all__`, `__version__`), then the other imports (PEP 8). | all |
| STRUCT-008 | A script has no statements at module level other than imports, constants, definitions and the `__main__` guard (Google 3.17). | S |
| STRUCT-009 | The first line of the file, or the second after a shebang, is `# python-kind: script`, `# python-kind: library` or `# python-kind: test`. The checker never infers the profile (F7). A file with no valid declaration fails here, and only the rules that apply to all profiles are judged on it. | all |

## 2. Header (HDR)

The module docstring is the header, because it is what Python tools read.

| ID | Draft rule | Profiles |
| --- | --- | --- |
| HDR-001 | A script's first line is exactly `#!/usr/bin/env python3`. A library or test has no shebang. | all |
| HDR-002 | The first statement is a module docstring. A test module is exempt (Google 3.8.2.1). | S, L |
| HDR-003 | The docstring's first line is one sentence ending in a full stop, saying what the file is for. | all |
| HDR-004 | A script's docstring has `Usage:` and `Exit codes:` sections, in that order after the summary, so that it can serve as the usage message (PEP 257). | S |
| HDR-005 | No suppression comments for any tool, in any letter case: `noqa`, `type: ignore`, `pyright: ignore`, `mypy:`, `pylint: disable`, `nosec`, `fmt: off`, `fmt: skip`, `isort: skip`, `pragma: no cover` (A3, F5; matches Bash HDR-005). | all |

## 3. Layout (LAY)

| ID | Draft rule | Profiles |
| --- | --- | --- |
| LAY-001 | The file is UTF-8 with no byte order mark. | all |
| LAY-002 | Lines end in LF only. | all |
| LAY-003 | Indentation is spaces only, in steps of four. | all |
| LAY-004 | No trailing whitespace. The file ends with exactly one newline. | all |
| LAY-005 | No line is longer than 79 characters, including an inline comment on it (B1, PEP 8). A line whose only content is a URL or a single string literal with no whitespace is exempt (Google 3.2). | all |
| LAY-006 | No comment-only line and no docstring line is longer than 72 characters (B1, PEP 8). A line whose only content is a URL is exempt (Google 3.2). | all |
| LAY-007 | No bidirectional-override characters anywhere (Trojan Source). No control characters other than tab inside string literals. | all |
| LAY-008 | No confusable Unicode characters in strings, comments or names. The checker's own pinned list holds the Cyrillic and Greek letters and the typographic punctuation that look like ASCII. | all |
| LAY-009 | One statement per line: no semicolons, and no body on the same line as `if`, `for`, `while`, `with`, `try`, `def` or `class` (B4). | all |
| LAY-010 | No backslash line continuation; use parentheses (B3). | all |
| LAY-011 | Strings use double quotes, except where the string contains a double quote and no single quote. Docstrings and multi-line strings use `"""` (B2). | all |
| LAY-012 | A single-element tuple has a trailing comma: `(x,)` (B5). | all |
| LAY-013 | No redundant parentheses in `return`, `if`, `while` or `not` (`if (x):`, `return (x)`, `not(x)`), other than for a tuple or a line continuation (Google 3.3). | all |

## 4. Naming (NAME)

| ID | Draft rule | Profiles |
| --- | --- | --- |
| NAME-001 | Functions, methods, variables and parameters are `snake_case`. | all |
| NAME-002 | Classes, type aliases and type variables are `PascalCase`. An exception class ends in `Error`, or `Warning` if it derives from `Warning` (D2). | all |
| NAME-003 | Module-level constants (assigned once, never rebound) are `UPPER_CASE`. | all |
| NAME-004 | No name shadows a builtin (`list`, `id`, `type`, `input`, ...). | all |
| NAME-005 | No single-letter names, except: `i`, `j` and `k` as loop counters, `e` in `except ... as e`, `f` in `with ... as f`, `_`, and a single capital letter as a type variable (`T`, `K`, `V`). Never `l`, `O` or `I` (D1). | all |
| NAME-006 | The file is not named after a standard-library module (`json.py`, `random.py`), so it cannot shadow one on import. | all |
| NAME-007 | Test functions start `test_`. Test files are named `test_*.py`. | T |
| NAME-008 | The first parameter of a method is `self`, and of a class method is `cls`. | all |
| NAME-009 | The file name is `lower_with_under.py`: lower-case letters, digits and underscores, with no dashes (Google 3.16). | all |
| NAME-010 | No name of the form `__x__` other than the ones Python defines (Google 3.16). | all |
| NAME-011 | No attribute or method name with a leading double underscore and no trailing one (name mangling) (Google 3.16). | all |

## 5. Imports (IMP)

| ID | Draft rule | Profiles |
| --- | --- | --- |
| IMP-001 | No wildcard imports (`from x import *`). | all |
| IMP-002 | Absolute imports only. No relative imports (C2). | all |
| IMP-003 | All imports at the top of the module, in the place STRUCT-007 gives. None inside functions, classes or `try`. | all |
| IMP-004 | Imports are in two groups, the standard library and then everything else, each sorted by module path ignoring case and separated by one blank line. The standard-library list is the checker's own pinned list, never the running interpreter's. | all |
| IMP-005 | One module per `import` statement. `from x import a, b` is allowed (C1). | all |
| IMP-006 | No banned modules: `pickle`, `marshal`, `shelve`, `telnetlib`, `ftplib`. | all |
| IMP-007 | An `if TYPE_CHECKING:` block holds imports only. | all |
| IMP-008 | A name imported inside `if TYPE_CHECKING:` is used only in annotations. | all |

## 6. Typing (TYPE)

Presence and form only. Whether the types are right is a correctness judgement, which is out of scope.

| ID | Draft rule | Profiles |
| --- | --- | --- |
| TYPE-001 | Every parameter of every public function and method is annotated, except `self` and `cls`. This includes `*args`, `**kwargs` and keyword-only parameters. A name starting `_` is not public, nor is anything inside a function. The test profile is exempt (decision F8, revised 30 November 2026). | S, L |
| TYPE-002 | Every public function and method has a return annotation, including `-> None` on `__init__` of a public class. The test profile is exempt (decision F8, revised). | S, L |
| TYPE-003 | No `Any` in the signature of a public function or method (decision F7). | all |
| TYPE-004 | Built-in generics (`list[int]`), not `typing.List`, `Dict`, `Set`, `FrozenSet`, `Tuple`, `Type` or `Text` (Google 3.19.11). `X \| None`, not `Optional[X]` or `Union`. | all |
| TYPE-005 | A type alias is declared with the `type` statement (PEP 695) or annotated `TypeAlias`, never a bare assignment. Generics use type-parameter syntax (decision B6). | all |
| TYPE-006 | No string annotations, except for a name defined later in the same file. | all |
| TYPE-007 | No `# type:` comments. | all |
| TYPE-008 | No implicit `Optional`: a parameter that defaults to `None` has `\| None` in its annotation. | all |
| TYPE-009 | Generic types are parameterised: `list[str]`, not bare `list`. | all |

## 7. Docstrings (DOC)

| ID | Draft rule | Profiles |
| --- | --- | --- |
| DOC-001 | Every public function, class and method has a docstring. Names starting `_` need none, nor do methods marked `@typing.override` (E3, E4). In the test profile, test modules, test classes and `test_` functions need none (Google 3.8.2.1). | all |
| DOC-002 | A docstring uses `"""`. Its summary is one sentence ending in a full stop. A one-line docstring closes on the same line (PEP 257). | all |
| DOC-003 | A multi-line docstring has a blank line after the summary, and its closing `"""` is on its own line (PEP 257). | all |
| DOC-004 | Sections use Google form: `Args:`, `Returns:`, `Yields:`, `Raises:`, in that order, each followed by indented entries (E1). | all |
| DOC-005 | A generator's docstring has `Yields:`, not `Returns:`. | all |
| DOC-006 | `Args:` names exactly the function's parameters, in order, with `*args` and `**kwargs` written so. Not `self` or `cls` (Google 3.8.3). | all |
| DOC-007 | A function with a `return` that gives a value, or a `yield`, has `Returns:` or `Yields:` (Google 3.8.3). | all |
| DOC-008 | A class with public instance attributes set in `__init__` has an `Attributes:` section naming them. Properties are not listed (Google 3.8.4). | all |

## 8. Comments (CMT)

Nothing judges whether a comment says something useful.

| ID | Draft rule | Profiles |
| --- | --- | --- |
| CMT-001 | No commented-out code. A comment is code when its text parses as an assignment (including `+=` and an annotated assignment with a value), as a call `name(...)` with its brackets, or as a `def`, `class`, `if`, `for` or `while` header ending in `:`. | all |
| CMT-002 | `TODO`, `FIXME` and `XXX` take the form `# TODO(ABC-123): text`, naming a ticket and never a person (E7). | all |
| CMT-003 | No `# -*- coding` line, since LAY-001 fixes the encoding. | all |
| CMT-004 | A comment starts with `# `. An inline comment has at least two spaces before the hash (PEP 8). | all |

## 9. Functions (FUNC)

| ID | Draft rule | Profiles |
| --- | --- | --- |
| FUNC-001 | Cyclomatic complexity is at most 8 (G1, Repository decision 003). | all |
| FUNC-002 | A function is at most 40 lines, from its `def` line to its last line (G3, revised). | all |
| FUNC-003 | At most 5 parameters, not counting `self` and `cls`. More go after `*` as keyword-only (G4). | all |
| FUNC-004 | Block nesting depth is at most 3 (`if`, `for`, `while`, `with`, `try`, `match`) (G5). | all |
| FUNC-005 | No mutable defaults (`[]`, `{}`, `set()`) and no call as a default. | all |
| FUNC-006 | A function is defined inside another only if it reads a local of the enclosing function other than `self` or `cls` (decision F2). | all |
| FUNC-007 | No lambda assigned to a name; use `def`. | all |
| FUNC-008 | At most 4 `return` statements (G6). | all |
| FUNC-009 | A boolean parameter is keyword-only. | L |
| FUNC-010 | No `functools.reduce`. | all |
| FUNC-011 | Either every `return` in a function returns a value, or none does (decision F5, PEP 8). | all |

## 10. Classes (CLS)

Only what one file shows. A hierarchy that crosses files is out of scope.

| ID | Draft rule | Profiles |
| --- | --- | --- |
| CLS-001 | At most 15 methods and 10 public attributes per class (G8). | all |
| CLS-002 | Inheritance depth within the file is at most 2. | all |
| CLS-003 | No mutable class attributes (`[]`, `{}`, `set()`), except a dataclass `field(default_factory=...)`. | all |
| CLS-004 | Zero-argument `super()`. | all |
| CLS-005 | A class that defines `__eq__` also defines `__hash__` or sets it to `None`. | all |
| CLS-006 | No Java-style accessors: a method `get_x(self)` that only returns `self._x`, or `set_x` that only assigns it. Use an attribute or `@property`. | all |
| CLS-007 | No `@staticmethod`. A method that uses neither `self` nor `cls` becomes a module function (decision F3). | all |
| CLS-008 | No `__del__`. | all |
| CLS-009 | Abstract bases use `abc.ABC` and `@abstractmethod`, or `typing.Protocol`. No `raise NotImplementedError` as a signal. | all |
| CLS-010 | No multiple inheritance, except from `Protocol`, `ABC` or a mixin class named `*Mixin`. | all |
| CLS-011 | A class that defines one of `__lt__`, `__le__`, `__gt__`, `__ge__` defines all four, or is decorated with `functools.total_ordering` (decision F6, PEP 8). | all |

## 11. Data shapes (DATA)

| ID | Draft rule | Profiles |
| --- | --- | --- |
| DATA-001 | `typing.NamedTuple`, not `collections.namedtuple`. | all |
| DATA-002 | A class whose only method is `__init__`, which only assigns its parameters to `self`, is a `@dataclass`. | all |
| DATA-003 | A function returns a tuple literal of at most 3 elements. More is a `NamedTuple` or dataclass. | all |
| DATA-006 | No mutable dataclass field defaults; use `field(default_factory=...)`. | all |

## 12. Control flow (FLOW)

| ID | Draft rule | Profiles |
| --- | --- | --- |
| FLOW-001 | A comprehension has one `for` clause and at most one `if` (decision F1, Google 2.7). | all |
| FLOW-002 | No comprehension used for its side effects (an expression statement that is a comprehension). | all |
| FLOW-003 | A `for` loop whose body only appends to a list, optionally under one `if`, is a comprehension. | all |
| FLOW-004 | An `if`/`elif` chain of 4 or more branches comparing the same name to literals, or testing it with `isinstance`, is a `match`. | all |
| FLOW-005 | A `match` ends with `case _:`. | all |
| FLOW-006 | No `else` after a branch that ends in `return`, `raise`, `break` or `continue`. | all |
| FLOW-007 | No `for ... else` and no `while ... else`. | all |
| FLOW-008 | No `while True` without a `break` in its body. | all |
| FLOW-009 | No `global` and no `nonlocal`. | all |
| FLOW-010 | No expression statement with no effect (a bare name, attribute, literal or comparison). | all |
| FLOW-011 | No `if` whose only statement is another `if` with no `else`; join the conditions with `and`. | all |
| FLOW-012 | `if c: return True` followed by `return False` (or the reverse) is `return c` or `return not c`. | all |
| FLOW-013 | A `with` whose only statement is another `with` is one `with` with both contexts. | all |
| FLOW-014 | No `return` or `return None` as the last statement of a function that returns nothing. | all |
| FLOW-015 | `zip` passes `strict=`. | all |

## 13. Idioms (IDIOM)

A closed list. Each shape has one fix.

| ID | Shape | Fix | Profiles |
| --- | --- | --- | --- |
| IDIOM-001 | `for i in range(len(x))` | `enumerate(x)` | all |
| IDIOM-002 | `%` or `.format()` string formatting | an f-string | all |
| IDIOM-003 | `os.path` functions | `pathlib.Path` | all |
| IDIOM-004 | `== None`, `!= None`, `== True`, `== False`, `is True`, `is False` | `is None`, `is not None`, or the value itself | all |
| IDIOM-005 | `type(x) == T` | `isinstance(x, T)` | all |
| IDIOM-006 | `map` or `filter` with a lambda | a comprehension | all |
| IDIOM-007 | `dict.keys()` in a membership test or loop | the dict itself | all |
| IDIOM-008 | `if k in d:` then `d[k]`, else a default | `d.get(k, default)` | all |
| IDIOM-009 | A file, socket, lock or connection opened outside `with` | `with` | all |
| IDIOM-010 | `datetime.utcnow()`, or `datetime.now()` with no `tz` | `datetime.now(UTC)` | all |
| IDIOM-011 | `a < b and b < c` | `a < b < c` | all |
| IDIOM-012 | `not x is None`, `not x in y` | `x is not None`, `x not in y` | all |
| IDIOM-013 | A slice compared to a string (`s[:3] == "abc"`) | `s.startswith("abc")`, `s.endswith(...)` | all |
| IDIOM-014 | `is` or `is not` with a literal other than `None`, `True` or `False` | `==` | all |
| IDIOM-015 | `str()` or `repr()` inside an f-string field | `!s` or `!r` | all |
| IDIOM-016 | `dict()`, `list()` or `tuple()` with no arguments | `{}`, `[]`, `()` | all |
| IDIOM-017 | `for x in f.readlines()` | `for x in f` (Google 2.8) | all |

## 14. Magic values (NUM)

| ID | Draft rule | Profiles |
| --- | --- | --- |
| NUM-001 | A numeric literal other than `0`, `1`, `-1` and `2` appears only on the right-hand side of a module-level `UPPER_CASE` assignment, as an `Enum` or `NamedTuple` field value, as a parameter default, or as a slice bound (G9). | L, S |
| NUM-002 | The same string literal, other than the empty string and docstrings, appears at most twice in a file; more becomes a constant (G10). | L, S |

## 15. Regular expressions (RE)

| ID | Draft rule | Profiles |
| --- | --- | --- |
| RE-001 | A pattern passed to `re` is a string literal or a module-level constant, never built at run time. | all |
| RE-002 | A pattern literal is a raw string. | all |
| RE-003 | A pattern used in a function is compiled once at module level with `re.compile`. | L, S |
| RE-004 | The pattern compiles. The checker calls `re.compile` on the literal, treating the pattern as data, not code (A4; recorded in decision 002 under F9 and AC12). | all |
| RE-005 | A pattern longer than 40 characters uses `re.VERBOSE` (G11). | all |
| RE-006 | No nested unbounded quantifiers (`(a+)+`, `(a*)*`, `(.*)*`), from a small fixed list of catastrophic shapes. | all |

## 16. Exceptions (ERR)

| ID | Draft rule | Profiles |
| --- | --- | --- |
| ERR-001 | No bare `except:` (decision F4). | all |
| ERR-002 | `except Exception` or `except BaseException` only if the handler re-raises. | L |
| ERR-003 | No handler whose body is only `pass`, `...` or `continue`. | all |
| ERR-004 | A `raise` inside a handler uses `from`, naming the caught exception or `None`. | all |
| ERR-005 | No `return`, `break` or `continue` in `finally`. | all |
| ERR-006 | A `try` body has at most 5 statements (G7). | all |
| ERR-007 | Custom exceptions derive from `Exception` or a subclass, never `BaseException`. | all |
| ERR-008 | `sys.exit` and `raise SystemExit` appear only in `main()` or the `__main__` block. | all |
| ERR-009 | No `assert` outside tests, because `python -O` removes it. | L, S |
| ERR-010 | Never raise `Exception` or `BaseException` itself; raise a specific class. | all |
| ERR-011 | No exception constructed and not raised (an expression statement that only calls an exception class). | all |
| ERR-012 | No comparison of `.errno`; catch the `OSError` subclass instead (PEP 8). | all |

## 17. Logging and output (LOG)

| ID | Draft rule | Profiles |
| --- | --- | --- |
| LOG-001 | A module that logs has `logger = logging.getLogger(__name__)` at module level. | L, S |
| LOG-002 | No calls on the root logger (`logging.info(...)`). | L, S |
| LOG-003 | Log calls pass arguments lazily (`logger.info("x %s", v)`), never as an f-string or by concatenation. | all |
| LOG-004 | `logging.basicConfig` and handler setup appear only in `main()`. | S |
| LOG-005 | No `print` in a library. | L |
| LOG-006 | `logger.exception` only inside an `except` block. An `except` that logs and does not re-raise uses `logger.exception`. | all |

## 18. Dynamism (DYN)

Banning these is what makes the scope and import rules sound.

| ID | Draft rule | Profiles |
| --- | --- | --- |
| DYN-001 | No `eval`, `exec` or `compile`. | all |
| DYN-002 | No `__import__` and no `importlib.import_module`. | all |
| DYN-003 | `getattr`, `setattr`, `hasattr` and `delattr` only with a string literal name. | all |
| DYN-004 | No assignment to an attribute of an imported module or class (monkeypatching), except in tests. | L, S |
| DYN-005 | No `globals()`, `locals()` or `vars()`. | all |
| DYN-006 | No metaclasses other than `abc.ABCMeta`, and no `__init_subclass__`. | all |
| DYN-007 | No change to `sys.path`, `sys.meta_path` or `sys.modules`, and no `sys._getframe` (Google 2.3, 2.19). | all |
| DYN-008 | No `__get__`, `__set__`, `__delete__` or `__set_name__` defined in a class (Google 2.13). | all |

## 19. Input and output (IO)

| ID | Draft rule | Profiles |
| --- | --- | --- |
| IO-001 | `open`, `Path.open`, `read_text` and `write_text` pass `encoding=` in text mode. | all |
| IO-002 | `subprocess` calls take a list, never `shell=True`. | all |
| IO-003 | `subprocess.run` passes `check=` and `timeout=`. | all |
| IO-004 | No `os.system`, `os.popen` or `os.exec*`. | all |
| IO-005 | Network calls from a closed list (`urllib.request.urlopen`, `socket.create_connection`, `requests.*`, `httpx.*`) pass `timeout=`. | all |
| IO-006 | No `input()` in a library. | L |

## 20. Security (SEC)

| ID | Draft rule | Profiles |
| --- | --- | --- |
| SEC-001 | No `verify=False` and no unverified SSL contexts. | all |
| SEC-002 | No `hashlib.md5` or `sha1` unless `usedforsecurity=False`. | all |
| SEC-003 | No `tempfile.mktemp`. | all |
| SEC-005 | No `yaml.load` without `Loader=SafeLoader`; use `yaml.safe_load`. | all |
| SEC-006 | No string literal, other than the empty string, assigned to a sensitive name: one with a `_`-separated part PASSWORD, PASSWD, SECRET, TOKEN, KEY, CREDENTIAL, CREDENTIALS or PRIVATE, in any letter case. A name whose last part is FILE, PATH, DIR, SHA256, SHA512, CHECKSUM or DIGEST is not sensitive. | L, S |
| SEC-007 | No call of a parsing function of `xml.etree`, `xml.dom` or `xml.sax` (`parse`, `fromstring`, `XML`, `iterparse`, `parseString`). Building or writing XML is allowed. | all |
| SEC-008 | No `breakpoint()`, and no import of `pdb` or `ipdb`. | all |
| SEC-009 | No SQL built by string formatting: an f-string, `%`, `.format()` or `+` whose literal part starts with `SELECT`, `INSERT`, `UPDATE`, `DELETE` or `WITH` passed to `execute`. | all |
| SEC-010 | No `"0.0.0.0"` literal. | all |
| SEC-011 | No literal path under `/tmp` or `/var/tmp`; use `tempfile`. A bare `/tmp` or `/var/tmp` listed in a module-level tuple, list or set that is assigned whole to a name is data and is allowed. | all |

## 21. Scope (SCOPE)

The hardest family, and the one with the most value.

| ID | Draft rule | Profiles |
| --- | --- | --- |
| SCOPE-001 | No unused imports. An import named in `__all__` counts as used. | all |
| SCOPE-002 | No unused local variables. `_` and names starting `_` are exempt. | all |
| SCOPE-003 | No undefined names: every name read is bound in the file, is a builtin, or is imported. | all |
| SCOPE-004 | No name redefined in the same scope before it is used. | all |
| SCOPE-005 | No closure in a loop that captures the loop variable by reference. | all |
| SCOPE-007 | A `for` target is not reassigned in the loop body. | all |
| SCOPE-008 | A loop variable that the body does not use is named `_`. | all |

## 22. Waste (PERF)

Real performance is never judged. These shapes are always slower and no clearer.

| ID | Shape | Fix | Profiles |
| --- | --- | --- | --- |
| PERF-001 | `sorted(x)[0]`, `sorted(x)[-1]` | `min(x)`, `max(x)` | all |
| PERF-002 | `x in [a, b, c]` with literal members | a tuple or set literal | all |
| PERF-003 | `len(x) == 0`, `len(x) > 0`, `if len(x):` as a condition | `not x`, `x` | all |
| PERF-004 | `any([...])`, `all([...])` | a generator | all |
| PERF-005 | `list(...)` around a comprehension, or `list(x)` in `for ... in` | the comprehension, or `x` | all |
| PERF-006 | String `+=` in a loop | `"".join` | all |

## 23. Tests (TEST)

| ID | Draft rule | Profiles |
| --- | --- | --- |
| TEST-001 | `pytest.raises` names a specific exception class, not `Exception`, and passes `match=`. | T |

## Dropped after the proxy test

- **DATA-004** (a dataclass never mutated in the file is `frozen=True`). Other files may mutate it.
- **DATA-005** (related constants become an `Enum`). It flagged `EXIT_*` codes and `ROUND_*` strings, where an `Enum` changes behaviour.
- **SEC-004** (`random` used for secrets, judged by name). It flagged a MIME boundary token.
- **SCOPE-006** (unused parameters). 246 hits in the house code, nearly all methods that override a base in another file.

## Deferred to a later version

- **DOC `Raises:` required for each direct raise** (E5). Ruff has it only in preview, and Google narrows it.
- **Imperative mood in the docstring summary** (E2). Checking it needs a word list, which is a heuristic.
- **Module docstring listing the exports** (E6). It duplicates `__all__`.

## Size

23 families and 189 draft rules. For comparison, Bash has 170 rules in 29 families, Compose 43 in 9 and Dockerfile 52 in 15. The proxy rules may still fall out after the corpus test.

## Next steps

1. Re-read Google sections 3.13 to 3.19 directly, since they came from a summary.
2. Write the decision notes: the 3.12 runtime floor (A1), `re.compile` on a literal (A4), and the profiles (A2).
3. Build a corpus to test the proxy rules against.
4. Turn the approved rule texts into the standard document, with reasons, fixes and principle links, in the form of the other flavours.
