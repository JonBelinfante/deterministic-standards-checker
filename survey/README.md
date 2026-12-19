# survey

A report-only survey of Python code (Repository decision 007). It counts:
- repeated runs of statements (Don't Repeat Yourself, DRY);
- definitions and parameters nothing uses, and unreachable statements (You Aren't Going to Need It, YAGNI);
- the Python standard's findings on unused code, performance and idioms;
- three candidate patterns that have no rule yet.

It gives numbers and examples, never a verdict, and it never runs the code it reads.

## Use

From the repository root, with Python 3.12:

```bash
PYTHONPATH=python:. python3.12 -B -m survey python --root . \
    --context bash/tests --json out.json --markdown out.md bash/bashcheck

PYTHONPATH=python:. python3.12 -B -m survey history --repo . \
    --before d9da84d --after e4e4e61 --context bash/tests bash/bashcheck
```

- **Measured paths** are the positional arguments. Each is a package in the tables.
- **`--context PATH`** adds files that count only as readers of names. Use it for tests and tools, so a function only they call is reported as "used only by tests" and not as unused.
- **`--entry NAME`** marks a name as used, for example a function another program calls.
- **`--min-lines N`** and **`--min-nodes N`** set the smallest repeated run. The defaults are 6 lines and 40 syntax nodes.
- **`history`** takes each commit's files with `git archive` into a temporary folder. The working tree is not touched.

## What each number means

- **Code lines** leave out blank lines, comments and docstrings. Every share and rate is of code lines, so a file with long docstrings is not made to look better.
- **Repeated in package %** is the share of code lines in a run that also appears elsewhere in the same package, at least once. **Repeated only across packages %** is the share repeated only in another package. In this repository, most repetition across packages is deliberate: each flavour keeps its own copy (Compose decision 001).
- **The kind of a repeated run** says how far the copies differ:
  - *identical*: the same code;
  - *values differ*: the same code with other constants, so a function with parameters would do;
  - *names differ*: other names as well;
  - *calls differ*: they call a different function, so the function could be passed in.
- **Unused definitions** are functions, classes and methods whose name nothing reads outside their own body. **Used only by tests** are those read only in test files.
- **Unused parameters** are parameters their function never reads.
- **Unreachable** counts statements after a `return`, `raise`, `break` or `continue` in the same block.
- **Findings** are those of `pythoncheck`, the Python standard's checker. A file that does not declare its profile is judged as the profile its name and main guard suggest. That way, code written before the standard is judged by the same rules as code written to it.
- **Candidates** are the three patterns described in `candidates.py`: list membership in a loop, a regex built in a loop, and taking from or adding to the front of a list in a loop.

## Limits

- **Names are matched by text, not resolved.** Two definitions with one name are both used when either is. Any string that is an identifier counts as a use, so a `getattr` table is seen, but a function whose name appears in an unrelated string is hidden.
- **Some methods are left out.** A method an outside class may call, such as a hook of `unittest.TestCase` or `ast.NodeVisitor`, cannot be told from one nobody calls. Methods of a class with a base from outside the files are left out, as are names in double underscores, `main`, `test*`, `setUp*`, `tearDown*` and `visit_*`.
- **Some parameters are left out.** Where the caller fixes the parameters, they are not judged: a function passed as a value, a method another class also defines, a stub.
- **Repetition is judged by shape.** Two runs with the same shape may still mean different things. The examples are there to be read and sorted into "fair", "debatable" and "wrong".

## Develop

From `survey/`: `make test`, `make branch` (100 per cent of lines and branches), `make standard` (no findings of the Python standard), or `make check` for all three.
