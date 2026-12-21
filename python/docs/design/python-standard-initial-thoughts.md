# Python standard: initial thoughts

Status: notes only, 29 November 2026. Nothing here is decided, and no code is written. The decisions in the last section are Jon's.

## Why Python fits

- `ast` and `tokenize` are in the standard library and never execute the input, so the checker keeps its standard-library-only, never-execute constraints.
- `symtable` gives compiler-grade scope information.
- The checker would be Python itself, so AC14 (the checker meets its own standard) could apply for the first time. The existing `tools/` and `bashcheck` code is a ready corpus.

## Where the rules come from

| Source | What it gives us |
| --- | --- |
| PEP 8, 257, 484/526, 263 | Naming, docstrings, annotations, encoding declaration. Each rule can cite a PEP as its rationale. |
| Ruff, flake8, pylint | The best catalogue. Useful families: pyflakes (F), bugbear (B), bandit (S), mccabe (C90), naming (N), docstrings (D), pyupgrade (UP), pathlib (PTH), `print` (T20), blind except (BLE), commented-out code (ERA). |
| mypy, pyright strict | Annotations must be present. We can check that they exist, not that they are right (correctness is a non-goal). |
| CPython itself | `SyntaxWarning`, `DeprecationWarning` and `-W error` catch invalid escape sequences, `is` with a literal and `assert` on a tuple. Cheap to replicate from the AST. |
| Black, ruff format | They own layout. |

## Candidate rule families

1. **Structure.** Must parse, UTF-8, spaces for indentation, module docstring, `main()` and a `__main__` guard for scripts, size limits.
2. **Banned dynamism.** No `eval`, `exec`, `__import__`, `pickle`, `os.system` or `shell=True`. No `from x import *`, no `global`, `getattr` with computed names only under limits. This is the Python version of the Dockerfile "simple shell" idea: the standard allows only the subset a parser can fully reason about.
3. **Error handling.** No bare `except`, no swallowed exceptions, `raise ... from`, `with open(..., encoding=...)`, `subprocess.run(check=True, timeout=...)`, no `assert` for validation (`-O` strips it).
4. **Hazards.** No mutable default arguments, no `== None`, no `type(x) ==`, no shadowed builtins, no file named after a stdlib module (`json.py`).
5. **Typing presence.** Annotations on every signature, no bare `Any`.
6. **Naming.** snake_case, PascalCase, UPPER_CASE, no single-letter names outside loops.
7. **Complexity.** Cyclomatic complexity of at most 8 (Repository decision 003), plus limits on function length, argument count and nesting depth. Numbers fixed in the checker, no config, as in Compose.
8. **Imports.** No unused imports, grouped and ordered, no imports inside functions.
9. **Modern idioms.** f-strings, `pathlib`, `logging` instead of `print` in libraries, no deprecated calls.
10. **Docs.** Docstrings on public items, no commented-out code.

## Risks

- **Version drift.** The `ast` output and the valid syntax change between Python versions, and 3.10 is end of life. A verdict that depends on the interpreter running the checker breaks determinism. We need a pinned baseline, as Bash has with 5.0. Newer syntax would fail under a named rule, and CI would run a matrix of interpreters to prove the verdicts match.
- **Comments and layout.** `ast` drops them, so those rules use `tokenize`. This is the same stated exception the Bash flavour has.
- **Scope analysis.** Unused or undefined names are the most valuable and most error-prone family. `__all__`, `TYPE_CHECKING`, `del` and conditional imports cause false positives. Banning dynamism (family 2) is what makes it sound.
- **Out of reach** without running code or cross-file checks: type correctness, taint analysis, dead code across modules, circular imports.

## Other ideas

- **Oracle.** A pinned ruff could play the role `buildx --check` played for Dockerfile and shfmt for Bash. Each rule maps to a ruff or pylint code, and verdicts are compared over a corpus.
- **Research note.** Before any design, list each candidate rule against its PEP, ruff code and pylint code, and agree the list.

## Decisions for Jon

1. **Baseline Python version.** Recommendation: 3.12, which is safe for the next year.
2. **Profiles.** Should the caller choose a profile (script, library, test), as with Dockerfile targets? Recommendation: yes, which matches constraint 9.
3. **Layout rules.** Keep them minimal (line length, indentation, trailing whitespace) and leave the rest to the formatter? Recommendation: yes.
