---
name: python-standard
description: Write or change Python so it conforms to the house Python standard (189 rules checked by a deterministic checker). Use whenever you create, edit or review a .py file, before writing any code, and when asked what the Python standard requires.
---

# The Python standard

The checker judges whether Python is **written to a house standard**. It never runs or imports the file, and never judges whether the code works. Every rule is decided from the one file alone, and the same file always gets the same verdict. There is no configuration, and nothing in a file can switch a rule off, so do not add a comment to silence a rule.

The full text of every rule, with its reason and fix, is in `references/standard.md`. Read the section for the family that you are working in. Complete files that conform are in `references/examples/`.

## First: declare the profile

Line 1 of every file, or line 2 after a shebang, says what it is: `# python-kind: script`, `# python-kind: library` or `# python-kind: test`. The rules that apply depend on it.

- **script**: starts with the shebang line `#!/usr/bin/env python3`, has one `main()` that returns an exit code, and ends with `if __name__ == "__main__":` calling `sys.exit(main())`. Its module docstring has `Usage:` and `Exit codes:` sections.
- **library**: lists its public names in `__all__` (only names that it defines) and runs nothing when it is imported.
- **test**: is named `test_*.py`, has no shebang and no `__main__` block, and needs no docstring on each test or on the test file.

## The order of a file

1. The header comment, `# python-kind: ...` (after the shebang in a script).
2. The module docstring. Its first line is one sentence ending in a full stop.
3. `from __future__` imports, then dunder assignments such as `__all__`, then imports, then the code.
4. At most 500 lines.

## What the checker requires, by family

| Family | In short |
| --- | --- |
| STRUCT | The file parses as Python 3.12 with no newer syntax (type-parameter defaults, template strings, `except A, B:`). A script has one `main()` and the `__main__` guard. A library has `__all__` and no code at module level beyond imports, constants and definitions. The module order is fixed. |
| HDR | A script starts with `#!/usr/bin/env python3`, a library or test has no shebang. A module docstring comes first (a test is exempt), and its first line is one sentence. A script's docstring has `Usage:` and `Exit codes:`. No comment that silences a tool (`noqa`, `type: ignore`, `pylint: disable`, `fmt: off`). |
| LAY | UTF-8, LF line endings, spaces only, no trailing space, one final newline. Code lines are at most 79 characters, comments and docstring lines at most 72. One statement per line, double quotes, no backslash continuation. |
| NAME | `snake_case` for functions, methods, variables and parameters. `PascalCase` for classes, and an exception class ends in `Error`. `UPPER_CASE` for module constants. No name that shadows a builtin, and no single-letter name except a few loop and context names. File names are `lower_with_under.py`, and not named after a standard-library module. |
| IMP | Imports at the top, absolute, one module per `import`, in two groups (standard library, then the rest), each sorted. No wildcard. No `pickle`, `marshal`, `shelve`, `telnetlib` or `ftplib`. |
| TYPE | Annotate every parameter and the return of a public function and method. Use `list[int]` and `X \| None`, not `typing.List` or `Optional`. No `Any` in a public signature. Declare a type alias with the `type` statement. No string annotations and no `# type:` comments. |
| DOC | A Google-style docstring on each public function, class and method, with `Args:`, `Returns:` or `Yields:`, and `Raises:` in that order. `Args:` names the parameters in order. A class lists its public attributes in `Attributes:`. |
| CMT | No commented-out code. A to-do is `# TODO(ABC-123): text`, naming a ticket. A comment starts with `# `, and an inline comment has two spaces before the hash. |
| FUNC | At most complexity 8, 40 lines, 5 parameters, nesting 3 and 4 returns. No mutable default. A boolean parameter is keyword-only. No lambda assigned to a name. |
| CLS | At most 15 methods and 10 public attributes. No mutable class attribute. No `@staticmethod`, no `__del__`, no multiple inheritance (except `Protocol`, `ABC` and a `*Mixin`). |
| DATA | `typing.NamedTuple`, not `collections.namedtuple`. A class that only stores its arguments is a `@dataclass`. A function returns a tuple of at most 3 elements. |
| FLOW | A comprehension has one `for` and at most one `if`. No `else` after a branch that returns, raises, breaks or continues. No nested `if` that `and` could join. No `for ... else`, `global` or `nonlocal`. A `while True` has a `break`. |
| IDIOM | No `range(len(x))`, no `%` or `.format()`, no `os.path`, no `== None` or `== True`, no `type(x) == T`. Open a file, socket or lock with `with`. Use `datetime.now(tz=...)`. |
| NUM | A number other than 0, 1, -1 and 2 has a name. A string used more than twice has a name. |
| RE | A pattern is a raw string literal or a module-level constant, compiled once at module level, and it compiles. A pattern over 40 characters uses `re.VERBOSE`. |
| ERR | No bare `except:`. `except Exception` only if the handler raises again. No handler that only passes. A `raise` in a handler uses `from`. A `try` body has at most 5 statements. `sys.exit` only in `main()`. No `assert` outside tests. Never raise `Exception` itself. |
| LOG | A module that logs has `logger = logging.getLogger(__name__)`. Pass log arguments lazily, not as an f-string. `basicConfig` only in `main()`. No `print` in a library. |
| DYN | No `eval`, `exec` or `compile`. No `__import__`. `getattr` and its kin only with a string literal name. No change to `sys.path`. No metaclass other than `abc.ABCMeta`. |
| IO | Open text files with `encoding=`. Pass a list to `subprocess`, never `shell=True`, and pass `check=` and `timeout=` to `subprocess.run`. A network call has `timeout=`. No `os.system`. No `input()` in a library. |
| SEC | No `verify=False`. No `hashlib.md5` or `sha1` without `usedforsecurity=False`. Use `yaml.safe_load`. No SQL built by string formatting. No `breakpoint()`. No string literal in a name such as `PASSWORD`, `SECRET`, `TOKEN` or `API_KEY`: read it from the environment. |
| SCOPE | No unused import or local variable. No undefined name. A loop variable that the body does not use is `_`. |
| PERF | No `sorted(x)[0]`, no `x in [a, b]` with literals, no `len(x) == 0`, no `any([...])`, no `list(...)` around a comprehension, no string `+=` in a loop. |
| TEST | `pytest.raises` names a specific exception class and passes `match=`. |

## Fixed numbers

Complexity 8. File 500 lines. Function 40 lines. Parameters 5 (not counting `self` and `cls`). Nesting 3. Returns 4. `try` body 5 statements. Class 15 methods and 10 public attributes. Numbers 0, 1, -1 and 2 need no name. A string may repeat twice. A regular expression over 40 characters needs `re.VERBOSE`. Lines 79 for code and 72 for comments and docstrings.

## A script that conforms

```python
#!/usr/bin/env python3
# python-kind: script
"""Report the lines and words of each named text file.

Usage:
    line_report.py [--verbose] FILE...

Exit codes:
    0  every file was read.
    1  a file could not be read.
    2  the arguments were not valid.
"""

import argparse
from collections.abc import Sequence
import logging
import pathlib
import sys

EXIT_OK = 0
EXIT_UNREADABLE = 1

logger = logging.getLogger(__name__)


def count(path: pathlib.Path) -> tuple[int, int]:
    """Count the lines and the words of a file.

    Args:
        path: The file to read.

    Returns:
        The number of lines and the number of words.
    """
    text = path.read_text(encoding="utf-8")
    return len(text.splitlines()), len(text.split())


def parse_arguments(argv: Sequence[str]) -> argparse.Namespace:
    """Read the command line.

    Args:
        argv: The arguments after the program name.

    Returns:
        The files to read, and whether to log in detail.
    """
    parser = argparse.ArgumentParser(description="Count lines and words.")
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("files", nargs="+", type=pathlib.Path)
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    """Report each named file.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    arguments = parse_arguments(sys.argv[1:] if argv is None else argv)
    level = logging.DEBUG if arguments.verbose else logging.INFO
    logging.basicConfig(level=level)
    status = EXIT_OK
    for path in arguments.files:
        try:
            lines, words = count(path)
        except OSError:
            logger.exception("cannot read %s", path)
            status = EXIT_UNREADABLE
        else:
            print(f"{path}: {lines} lines, {words} words")
    return status


if __name__ == "__main__":
    sys.exit(main())
```

## A library that conforms

```python
# python-kind: library
"""Count the lines, words and characters of a text."""

__all__ = ["TextStats", "count_words", "describe", "measure", "preview"]

from dataclasses import dataclass
import re

MAX_PREVIEW = 20
WORD = re.compile(r"[A-Za-z0-9_']+")


@dataclass(frozen=True)
class TextStats:
    """The size of a text.

    Attributes:
        lines: The number of lines.
        words: The number of words.
        characters: The number of characters.
    """

    lines: int
    words: int
    characters: int


def count_words(text: str) -> int:
    """Count the words in a text.

    Args:
        text: The text to count.

    Returns:
        The number of words. Punctuation does not make a word.
    """
    return len(WORD.findall(text))


def measure(text: str) -> TextStats:
    """Measure a text.

    Args:
        text: The text to measure.

    Returns:
        Its lines, words and characters.
    """
    return TextStats(len(text.splitlines()), count_words(text), len(text))


def describe(stats: TextStats) -> str:
    """Describe the size of a text in one line.

    Args:
        stats: The size, from `measure`.

    Returns:
        A sentence such as "2 lines, 3 words, 14 characters".
    """
    return (
        f"{stats.lines} lines, {stats.words} words, "
        f"{stats.characters} characters"
    )


def preview(text: str, limit: int = MAX_PREVIEW) -> str:
    """Cut a text to a limit, and mark the cut.

    Args:
        text: The text to show.
        limit: The most characters to keep.

    Returns:
        The text, or its first characters followed by three dots.
    """
    if len(text) <= limit:
        return text
    return text[:limit] + "..."
```

## After writing

Run the checker (see the `python-check` skill) on every file that you wrote or changed, and fix each finding. Do not tell the user that the code conforms until the exit code is 0.
