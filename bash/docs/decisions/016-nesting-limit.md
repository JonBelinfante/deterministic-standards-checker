# 016: The parser reads at most 64 levels of nesting

Date: 12 November 2026. Decided by Jon Belinfante (a safety cap only; no rule text changes).

## Context

The parser reads nested constructs by calling itself. A script with `$(` repeated 3,000 times made Python fail with `RecursionError`. This was an uncaught traceback that ended with Python's own exit code 1, which the contract reads as "does not conform". That is neither a failure under a rule nor the defined internal error.

The owner asked for a limit on recursion depth. LAY-007 already limits nested blocks to 3 (`max_nesting_depth`) but does not count `$( )`, `(( ))` or `[[ ]]`. It also runs after the parser, so it cannot stop the crash.

## Decision

- The parser counts how many statement lists and word parts it is reading inside one another. More than **64** is a parse error: `nested more than 64 levels deep`, at the line and column where the 65th level starts.
- The file then **fails under PRS-001**, like any unparseable file. The text of PRS-001 does not change: it already says the file must parse under the checker's own parser.
- The number is **fixed**, not read from Python. Every machine and every Python version accepts and refuses the same files. Python fails at about 150 levels, so 64 leaves a wide margin, including for a caller with a deep stack.
- Real scripts use far fewer levels. A command substitution inside a command substitution counts about two levels each, so about 31 nested `$( )` are accepted, and about 20 of `"$( )"`.
- LAY-007 and every other rule are unchanged. No golden result changes.

## Consequences

- The checker never fails with a traceback on nested input. This is tested on eight constructs, at the limit and at 3,000 levels, through the whole checker (`tests/test_limits.py`). A file at the limit passes through all 160 rules without a recursion error.
- PRS-001's fix text says to correct the syntax error and use `bash -n`; it does not mention depth. The message in the finding does. Say if the fix text should change; it would be a rule change with a changelog entry.
