# Python standard: proxy rule test

Status: run on 30 November 2026, as the decision A5 requires. A proxy rule is kept only if it flags no acceptable code.

## Method

`python/corpus/proxy_audit.py` is a throwaway paper audit, not checker code. It applies a rough version of each rule with `ast` to three sets of files: the house Bash checker (77 files), the house Compose checker (51 files) and the Python 3.9 standard library, without tests (565 files). Each set of hits was then read by hand. The house code is new, written to a standard. The standard library is old and varied, so it tests for false positives but is not a model of style.

## Results

| Rule | Hits (Bash, Compose, stdlib) | Verdict | Reason |
| --- | --- | --- | --- |
| DATA-002 | 0, 0, 7 | **Keep** | Every hit is a class that only copies its arguments. |
| FLOW-003 | 18, 10, 129 | **Keep** | The hits read are all comprehensions in waiting. The rule only fires on a one-statement body, optionally under one `if`. |
| FLOW-004 | 1, 0, 28 | **Keep** | The chains read (`base64`, `difflib`, `nodes.py`) are all a `match` in waiting. |
| DYN-006 | 0, 0, 16 | **Keep** | Hits are standard-library internals and `ctypes`. No application code uses a metaclass. |
| SEC-007 | 0, 0, 30 | **Narrow** | All hits are the `xml` package itself. Building XML is harmless, so the rule now judges only parse calls. There are no application samples to test it on. |
| DATA-004 | 1, 7, 1 | **Drop** | A dataclass that is never changed in this file may be changed by an importer, and one file cannot see that. |
| DATA-005 | 4, 1, 64 | **Drop** | It flagged `EXIT_*` exit codes and `ROUND_*` strings, where an `Enum` changes how the values are used. |
| SEC-004 | 0, 0, 1 | **Drop** | The one hit is a MIME boundary token, which is not a secret. A name cannot tell the two apart. |
| SCOPE-006 | 246, 65, 1,147 | **Drop** | Nearly all are methods that override a base in another file, so one file cannot tell whether the parameter is required. |

## What this does not prove

- No large body of application code with `xml` parsing, `random` secrets or metaclasses was available, so SEC-007's narrowing and the zero-hit rules are untested on real examples.
- The detectors are rough. The real rules need the same fixtures as every other flavour: a passing and a failing golden case per clause.
