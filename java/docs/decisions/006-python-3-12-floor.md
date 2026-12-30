# Java decision 006. The interpreter floor

Status: **taken by Jon (Repository decision 010, item 3, 22 December 2026). The test matrix is proposed with the design, for Jon. Approved by Jon with the design on 22 December 2026.**

## Decision

1. The checker needs Python 3.12 or later and nothing else (AC15). It uses the standard library only.
2. Its output is the same on Python 3.12, 3.13 and 3.14, on Ubuntu and macOS, so CI compares the verdicts of every cell with a `compare` job, as for Python and Markdown. The matrix was six cells when the design was approved. On 30 December 2026 the macOS cells of 3.13 and 3.14 were dropped, because macOS runners queue for a long time, so it is four cells: Ubuntu with 3.12, 3.13 and 3.14, and macOS with 3.12.
3. Nothing in the package reads Unicode data or version-dependent behaviour of the interpreter: the banned string methods and `unicodedata` (decision 013), `float`, `symtable`, `ast`, `tokenize` and `sys.setrecursionlimit` (decision 008). The things that can still differ between interpreters are the integer-to-string digit limit, which no code here uses, and the recursion limit, which no code here reaches.
4. The repository tools in `tools/` stay on Python 3.9 and never import `javacheck`. The flavour has its own complexity gate on 3.12 (`make py-complexity`), as Python and Markdown have.

## Why

AC24 asks for the same result on every supported interpreter. Because the parser is the checker's own and not `ast`, the Python drifts (Python decision 005) cannot occur; what is left is the use of interpreter data, which the architecture test bans.
