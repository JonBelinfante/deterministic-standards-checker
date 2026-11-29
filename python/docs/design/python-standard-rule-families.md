# Python standard: draft rule families

Status: first draft, 29 November 2026. Nothing here is approved. Rule IDs, texts and numbers are placeholders for discussion. The comparison against linters, Python best practice and community guidance comes next, as a separate document.

## Ground rules for every draft rule

A rule is admitted only if all four hold. There are no waivers and no warning tier, so a rule with common legitimate exceptions is narrowed until it has none, or dropped.

1. **Decidable from one file.** Its tree (`ast`), its tokens (`tokenize`) or its bytes settle it. Nothing is run, imported or followed.
2. **A bright line.** A fixed number, a named shape or a closed list.
3. **One named fix.** The finding says what to write instead.
4. **No common legitimate use** of the thing it forbids.

**Proposed baseline.** The files judged are Python 3.12, and the Python checker runs on Python 3.12 or later (option 2 in the initial notes). Its output is identical on 3.12, 3.13 and 3.14. The other three checkers stay at Python 3.9 or later.

**Profiles.** The caller names the profile: `script`, `library` or `test`. The checker never infers it (constraint 9, F7). The column "Profiles" says where a rule applies: S, L, T, or all.

**Thresholds.** Every number is fixed in the checker. There is no configuration, as in Compose and Dockerfile.

**Marks.** *Proxy* marks a rule that detects a recognisable form of a weaker choice; it is likely to give false positives, so it is drafted last and tested against a corpus before it is kept.

## Summary

| # | Family | Prefix | Judges | Source |
|---|---|---|---|---|
| 1 | Structure | STRUCT | Parse, baseline syntax, entry point, file size | tree |
| 2 | Header | HDR | Shebang, module docstring sections, suppression comments | tokens, tree |
| 3 | Layout | LAY | Encoding, line endings, indentation, whitespace, line length | bytes, tokens |
| 4 | Naming | NAME | PEP 8 case styles, shadowing, reserved file names | tree |
| 5 | Imports | IMP | Form, order, placement, banned modules | tree |
| 6 | Typing | TYPE | Annotations present, modern typing syntax | tree |
| 7 | Docstrings | DOC | Presence and shape on public items | tree |
| 8 | Comments | CMT | Commented-out code, TODO form, coding lines | tokens |
| 9 | Functions | FUNC | Complexity, size, arguments, nesting, defaults | tree |
| 10 | Classes | CLS | Object-oriented structure within one file | tree |
| 11 | Data shapes | DATA | NamedTuple, dataclass, enum where the shape calls for one | tree |
| 12 | Control flow | FLOW | Loops, comprehensions, `match`, early returns | tree |
| 13 | Idioms | IDIOM | Closed list of non-idiomatic shapes with a named fix | tree |
| 14 | Magic values | NUM | Unnamed numbers and repeated strings | tree |
| 15 | Regular expressions | RE | Pattern form, placement, validity | tree |
| 16 | Exceptions | ERR | Raising, catching, `finally`, exit | tree |
| 17 | Logging and output | LOG | Logger form, `print`, log call arguments | tree |
| 18 | Dynamism | DYN | Code built or changed at run time | tree |
| 19 | Input and output | IO | Files, processes, network calls | tree |
| 20 | Security | SEC | Known hazardous calls and arguments | tree |
| 21 | Scope | SCOPE | Unused, undefined and redefined names | tree, `symtable` |
| 22 | Waste | PERF | Closed list of wasteful shapes | tree |

## 1. Structure (STRUCT)

| ID | Draft rule | Profiles |
|---|---|---|
| STRUCT-001 | The file parses as Python 3.12. A file that does not parse fails here and gets no other findings (F4). | all |
| STRUCT-002 | No syntax newer than the baseline, judged identically on every supported interpreter. | all |
| STRUCT-003 | A script has one `main()` function and ends with `if __name__ == "__main__":` calling `sys.exit(main())`, or `raise SystemExit(main())`. | S |
| STRUCT-004 | A library or test has no `if __name__ == "__main__":` block and no statements at module level except imports, constants, definitions and `__all__`. | L, T |
| STRUCT-005 | The file is at most N lines (draft: 500). | all |
| STRUCT-006 | A library declares `__all__`, a literal list or tuple of strings, each naming a definition in the file. | L |

## 2. Header (HDR)

The module docstring is the header, because it is what Python tools read.

| ID | Draft rule | Profiles |
|---|---|---|
| HDR-001 | A script's first line is exactly `#!/usr/bin/env python3`. A library or test has no shebang. | all |
| HDR-002 | The first statement is a module docstring. | all |
| HDR-003 | The docstring's first line is one sentence ending in a full stop, saying what the file is for. | all |
| HDR-004 | A script's docstring has `Usage:` and `Exit codes:` sections, in that order after the summary. | S |
| HDR-005 | No suppression comments for any tool: `noqa`, `type: ignore`, `pylint: disable`, `pyright: ignore`, `mypy:`, `nosec`, `fmt: off`, `fmt: skip`, `pragma: no cover`, `isort: skip`, in any letter case (F5; matches Bash HDR-005). | all |

## 3. Layout (LAY)

Layout is otherwise left to a formatter. These are the lines a formatter does not settle or that the verdict needs.

| ID | Draft rule | Profiles |
|---|---|---|
| LAY-001 | The file is UTF-8 with no byte order mark. | all |
| LAY-002 | Lines end in LF only. | all |
| LAY-003 | Indentation is spaces only, in steps of four. | all |
| LAY-004 | No trailing whitespace; the file ends with exactly one newline. | all |
| LAY-005 | No line is longer than N characters (draft: 88, the Black and ruff default). | all |
| LAY-006 | No control characters other than tab inside string literals, and no bidirectional-override characters anywhere (Trojan Source). | all |

## 4. Naming (NAME)

| ID | Draft rule | Profiles |
|---|---|---|
| NAME-001 | Functions, methods, variables and arguments are `snake_case`. | all |
| NAME-002 | Classes, type aliases and type variables are `PascalCase`; exceptions end in `Error`. | all |
| NAME-003 | Module-level constants (assigned once, never rebound) are `UPPER_CASE`. | all |
| NAME-004 | No name shadows a builtin (`list`, `id`, `type`, `input`, ...). | all |
| NAME-005 | No single-letter names except loop indices in comprehensions and `for` targets, and `_`. | all |
| NAME-006 | The file is not named after a standard-library module (`json.py`, `random.py`), so it cannot shadow one on import. | all |
| NAME-007 | Test functions start `test_`; test files are named `test_*.py`. | T |

## 5. Imports (IMP)

| ID | Draft rule | Profiles |
|---|---|---|
| IMP-001 | No wildcard imports (`from x import *`). | all |
| IMP-002 | Absolute imports only; no relative imports. | all |
| IMP-003 | All imports at the top of the module, after the docstring and `from __future__`; none inside functions, classes or `try`. | all |
| IMP-004 | Imports in three groups (standard library, third party, local), each sorted, separated by one blank line. The standard-library list is the checker's own pinned list, never the running interpreter's. | all |
| IMP-005 | One module per `import` statement. | all |
| IMP-006 | No banned modules: `pickle`, `marshal`, `shelve`, `imp`, `telnetlib`, `ftplib` (cross-ref SEC). | all |
| IMP-007 | `if TYPE_CHECKING:` holds imports only. | all |

## 6. Typing (TYPE)

Presence and form only. Whether the types are right is a correctness judgement and out of scope.

| ID | Draft rule | Profiles |
|---|---|---|
| TYPE-001 | Every parameter except `self` and `cls` is annotated. | L, S |
| TYPE-002 | Every function has a return annotation, including `-> None`. | L, S |
| TYPE-003 | No bare `Any` in a public signature. | L |
| TYPE-004 | Built-in generics (`list[int]`), not `typing.List`; `X \| None`, not `Optional[X]` or `Union`. | all |
| TYPE-005 | Type aliases use the `type` statement (PEP 695), and generics use type parameter syntax. | all |
| TYPE-006 | No string annotations (forward references in quotes) except where a name is defined later in the same file. | all |
| TYPE-007 | No `# type:` comments. | all |

## 7. Docstrings (DOC)

| ID | Draft rule | Profiles |
|---|---|---|
| DOC-001 | Every public function, class and method has a docstring. | L, S |
| DOC-002 | A docstring uses `"""` and its summary line is one sentence ending in a full stop. | all |
| DOC-003 | A multi-line docstring has a blank line after the summary. | all |
| DOC-004 | A function that raises names each exception it raises directly in a `Raises:` section. | L |

## 8. Comments (CMT)

Nothing judges whether a comment says something useful.

| ID | Draft rule | Profiles |
|---|---|---|
| CMT-001 | No commented-out code: a comment block whose text parses as a Python statement (other than a single word or a sentence) fails. | all |
| CMT-002 | `TODO`, `FIXME` and `XXX` have the form `# TODO(owner): text, TICKET-123`. | all |
| CMT-003 | No `# -*- coding` line, since the encoding is fixed by LAY-001. | all |
| CMT-004 | A comment starts with `# ` (hash and one space); an inline comment has two spaces before the hash. | all |

## 9. Functions (FUNC)

| ID | Draft rule | Profiles |
|---|---|---|
| FUNC-001 | Cyclomatic complexity at most 8 (Repository decision 003). | all |
| FUNC-002 | At most N statements in a body (draft: 40). | all |
| FUNC-003 | At most 5 parameters, not counting `self` and `cls`; more go after `*` as keyword-only. | all |
| FUNC-004 | Block nesting depth at most 3 (`if`, `for`, `while`, `with`, `try`, `match`). | all |
| FUNC-005 | No mutable default arguments (`[]`, `{}`, `set()`, calls). | all |
| FUNC-006 | Nesting of functions, lambdas and comprehensions at most 2 (one nested function or lambda inside a function). | all |
| FUNC-007 | No lambda assigned to a name; use `def`. | all |
| FUNC-008 | At most N `return` statements (draft: 4). | all |
| FUNC-009 | A boolean parameter is keyword-only. | L |
| FUNC-010 | No `functools.reduce`. | all |

## 10. Classes (CLS)

Only what one file shows. A hierarchy that crosses files is out of scope.

| ID | Draft rule | Profiles |
|---|---|---|
| CLS-001 | At most N methods per class (draft: 15) and N public attributes (draft: 10). | all |
| CLS-002 | Inheritance depth within the file at most 2. | all |
| CLS-003 | No mutable class attributes (`[]`, `{}`, `set()`) except in a dataclass `field(default_factory=...)`. | all |
| CLS-004 | Zero-argument `super()`. | all |
| CLS-005 | A class that defines `__eq__` also defines `__hash__` or sets it to `None`. | all |
| CLS-006 | No Java-style accessors: a method `get_x(self)` that only returns `self._x`, or `set_x` that only assigns it; use an attribute or `@property`. | all |
| CLS-007 | A method that does not use `self` is a `@staticmethod` or a module function. | all |
| CLS-008 | No `__del__`. | all |
| CLS-009 | Abstract bases use `abc.ABC` and `@abstractmethod`, or `typing.Protocol`; no `raise NotImplementedError` as a signal. | all |
| CLS-010 | No multiple inheritance except from `Protocol`, `ABC` or mixin classes named `*Mixin`. | all |

## 11. Data shapes (DATA)

| ID | Draft rule | Profiles |
|---|---|---|
| DATA-001 | `typing.NamedTuple`, not `collections.namedtuple`. | all |
| DATA-002 | *Proxy.* A class whose only method is `__init__` and whose `__init__` only assigns its parameters to `self` is a `@dataclass`. | all |
| DATA-003 | A function returns a tuple literal of at most 3 elements; more is a `NamedTuple` or dataclass. | all |
| DATA-004 | A dataclass that is never mutated in the file is `frozen=True`. *Proxy.* | all |
| DATA-005 | A set of related module-level constants with a shared prefix (three or more) is an `Enum`. *Proxy.* | all |

## 12. Control flow (FLOW)

| ID | Draft rule | Profiles |
|---|---|---|
| FLOW-001 | A comprehension has at most 2 `for` clauses and at most 1 `if`. | all |
| FLOW-002 | No comprehension used for its side effects (an expression statement that is a comprehension). | all |
| FLOW-003 | *Proxy.* A `for` loop whose body only appends to a list (optionally under one `if`) is a comprehension. | all |
| FLOW-004 | *Proxy.* An `if`/`elif` chain of 4 or more branches comparing the same name to literals or with `isinstance` is a `match`. | all |
| FLOW-005 | A `match` has a final `case _:`. | all |
| FLOW-006 | No `else` after a branch that ends in `return`, `raise`, `break` or `continue`. | all |
| FLOW-007 | No `for ... else` and no `while ... else`. | all |
| FLOW-008 | No `while True` without a `break` in its body. | all |
| FLOW-009 | No `global` and no `nonlocal`. | all |

## 13. Idioms (IDIOM)

A closed list. Each shape has one fix.

| ID | Draft rule | Fix | Profiles |
|---|---|---|---|
| IDIOM-001 | `for i in range(len(x))` | `enumerate(x)` | all |
| IDIOM-002 | `%` or `.format()` string formatting | f-string | all |
| IDIOM-003 | `os.path` functions, `open(os.path.join(...))` | `pathlib.Path` | all |
| IDIOM-004 | `== None`, `!= None`, `== True`, `== False` | `is None`, the value itself | all |
| IDIOM-005 | `type(x) == T` | `isinstance(x, T)` | all |
| IDIOM-006 | `map` or `filter` with a lambda | comprehension | all |
| IDIOM-007 | `dict.keys()` in a membership test or loop | the dict itself | all |
| IDIOM-008 | `if x in d: v = d[x] else: v = default` | `d.get(x, default)` | all |
| IDIOM-009 | Manual open and close of a file, lock or connection | `with` | all |
| IDIOM-010 | `datetime.utcnow()`, `datetime.now()` with no `tz` | `datetime.now(UTC)` | all |
| IDIOM-011 | Chained comparison written with `and` (`a < b and b < c`) | `a < b < c` | all |

## 14. Magic values (NUM)

| ID | Draft rule | Profiles |
|---|---|---|
| NUM-001 | A numeric literal other than `0`, `1`, `-1` and `2` appears only on the right-hand side of a module-level `UPPER_CASE` assignment, as an `Enum` or `NamedTuple` field value, as a parameter default or as a slice bound. | L, S |
| NUM-002 | The same string literal (other than the empty string and docstrings) appears at most twice in a file; more is a constant. | L, S |

## 15. Regular expressions (RE)

| ID | Draft rule | Profiles |
|---|---|---|
| RE-001 | A pattern passed to `re` is a string literal or a module-level constant, never built at run time. | all |
| RE-002 | A pattern literal is a raw string. | all |
| RE-003 | A pattern used in a function is compiled once at module level with `re.compile`. | L, S |
| RE-004 | The pattern compiles. Decision needed: the checker calls `re.compile` on the literal, which treats the pattern as data, not code (F9, AC12). | all |
| RE-005 | A pattern longer than N characters (draft: 40) uses `re.VERBOSE`. | all |
| RE-006 | No nested unbounded quantifiers (`(a+)+`, `(a*)*`, `(.*)*`) from a small fixed list of catastrophic shapes. | all |

## 16. Exceptions (ERR)

| ID | Draft rule | Profiles |
|---|---|---|
| ERR-001 | No bare `except:`. | all |
| ERR-002 | `except Exception` or `except BaseException` only if the handler re-raises. | L |
| ERR-003 | No handler whose body is only `pass`, `...` or `continue`. | all |
| ERR-004 | A `raise` inside a handler uses `from` (the caught exception or `None`). | all |
| ERR-005 | No `return`, `break` or `continue` in `finally`. | all |
| ERR-006 | A `try` body has at most N statements (draft: 5). | all |
| ERR-007 | Custom exceptions derive from `Exception` or a subclass, never `BaseException`. | all |
| ERR-008 | `sys.exit` and `raise SystemExit` only in `main()` or the `__main__` block. | all |
| ERR-009 | No `assert` outside tests; `python -O` removes it. | L, S |
| ERR-010 | No raising of `Exception` or `BaseException` itself; raise a specific class. | all |

## 17. Logging and output (LOG)

| ID | Draft rule | Profiles |
|---|---|---|
| LOG-001 | A module that logs has `logger = logging.getLogger(__name__)` at module level. | L, S |
| LOG-002 | No calls on the root logger (`logging.info(...)`). | L, S |
| LOG-003 | Log calls pass arguments lazily (`logger.info("x %s", v)`), never an f-string or concatenation. | all |
| LOG-004 | `logging.basicConfig` and handler setup only in `main()`. | S |
| LOG-005 | No `print` in a library. | L |
| LOG-006 | `logger.exception` only inside an `except` block; an `except` that logs and does not re-raise uses `logger.exception`. | all |

## 18. Dynamism (DYN)

Banning these is what makes the scope and import rules sound.

| ID | Draft rule | Profiles |
|---|---|---|
| DYN-001 | No `eval`, `exec` or `compile`. | all |
| DYN-002 | No `__import__` and no `importlib.import_module`. | all |
| DYN-003 | `getattr`, `setattr`, `hasattr` and `delattr` only with a string literal name. | all |
| DYN-004 | No assignment to attributes of an imported module or class (monkeypatching), except in tests. | L, S |
| DYN-005 | No `globals()`, `locals()` or `vars()`. | all |
| DYN-006 | No metaclasses other than `abc.ABCMeta`, and no `__init_subclass__`. *Proxy.* | all |

## 19. Input and output (IO)

| ID | Draft rule | Profiles |
|---|---|---|
| IO-001 | `open` and `Path.open`, `read_text`, `write_text` pass `encoding=` in text mode. | all |
| IO-002 | `subprocess` calls take a list, never `shell=True`. | all |
| IO-003 | `subprocess.run` passes `check=` and `timeout=`. | all |
| IO-004 | No `os.system`, `os.popen` or `os.exec*`. | all |
| IO-005 | Network calls from a closed list (`urllib.request.urlopen`, `socket.create_connection`, `requests.*`, `httpx.*`) pass `timeout=`. | all |
| IO-006 | No `input()` in a library. | L |

## 20. Security (SEC)

| ID | Draft rule | Profiles |
|---|---|---|
| SEC-001 | No `verify=False` and no unverified SSL contexts. | all |
| SEC-002 | No `hashlib.md5` or `sha1` unless `usedforsecurity=False`. | all |
| SEC-003 | No `tempfile.mktemp`. | all |
| SEC-004 | No `random` for secrets or tokens; `secrets` instead. *Proxy* (judged by the name the result is assigned to). | all |
| SEC-005 | No `yaml.load` without `Loader=SafeLoader`; `yaml.safe_load` instead. | all |
| SEC-006 | No string literal assigned to a name containing `password`, `secret`, `token` or `key`, other than the empty string. | L, S |
| SEC-007 | No `xml.etree`, `xml.dom` or `xml.sax` parsing of untrusted input. *Proxy* (decision needed). | all |

## 21. Scope (SCOPE)

The hardest family and the one with the most value.

| ID | Draft rule | Profiles |
|---|---|---|
| SCOPE-001 | No unused imports (an import named in `__all__` counts as used). | all |
| SCOPE-002 | No unused local variables (`_` and names starting `_` are exempt). | all |
| SCOPE-003 | No undefined names: every name read is bound in the file, is a builtin or is imported. | all |
| SCOPE-004 | No name redefined in the same scope before it is used. | all |
| SCOPE-005 | No closure in a loop capturing the loop variable by reference. | all |
| SCOPE-006 | No unused function parameters, except in a method that overrides one defined in the same file or a `Protocol`. *Proxy.* | L |

## 22. Waste (PERF)

Real performance is never judged. These are shapes that are always slower and no clearer.

| ID | Draft rule | Fix | Profiles |
|---|---|---|---|
| PERF-001 | `sorted(x)[0]`, `sorted(x)[-1]` | `min(x)`, `max(x)` | all |
| PERF-002 | `x in [a, b, c]` with literal members | a tuple or set literal | all |
| PERF-003 | `len(x) == 0`, `len(x) > 0` as a condition | `not x`, `x` | all |
| PERF-004 | `any([...])`, `all([...])` | a generator | all |
| PERF-005 | `list(...)` around a comprehension or `list(x)` in `for ... in` | the comprehension or `x` | all |
| PERF-006 | String `+=` in a loop | `"".join` | all |

## Size

22 families, about 150 draft rules. For comparison, Bash has 170 rules in 29 families, Compose 43 in 9 and Dockerfile 52 in 15. The comparison step is expected to remove some and merge others.

## Open decisions

1. Python 3.12 as both the judged baseline and the checker's minimum (initial notes, option 2).
2. Profiles `script`, `library` and `test`, named by the caller.
3. RE-004 calling `re.compile` on a literal pattern.
4. HDR-005 banning `type: ignore` and `noqa`, which makes the standard strict on third-party typing gaps.
5. Which *proxy* rules survive a corpus test.
6. The draft numbers: line length 88, file length 500, body 40 statements, 5 parameters, nesting 3, try body 5.

## Next step

Compare each family against ruff, pylint, flake8 plugins, mypy and pyright strict, bandit, PEP 8, PEP 257, PEP 20, the Google Python Style Guide and community references. Record for each rule its matching codes, where the draft is stricter or looser, and what the sources have that the draft lacks.
