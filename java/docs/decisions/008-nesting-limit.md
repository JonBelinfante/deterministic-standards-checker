# Java decision 008. The nesting limit

Status: **proposed with the design, 22 December 2026, for Jon. Not approved.**

## Decision

The parser counts its own nesting: a block, a parenthesis, an argument list, a lambda, an anonymous or nested class, a generic argument list, an array initialiser and a conditional operand each add one level. A file that nests **more than 100 levels** (the 101st level is refused) fails STRUCT-001 at line 1, column 1, as a syntax error does. Binary expressions, `if` / `else if` chains and member chains (`a.b().c()`) are parsed in loops and add no level, so a long concatenation or a long chain is never refused.

An anonymous class body counts as three levels (the class body, its block and the member inside it), because it costs about 20 Python frames per level and 100 nested ones would reach the recursion limit of Python 3.12 (Jon, Q99, 23 December 2026). The entry point also turns a `RecursionError` into the nesting error, so no input can raise. A `switch` (statement or expression) counts as two levels, one for the `switch` and one for each case body, so 50 nested switches are read and the 51st is refused (Jon, Q97, 23 December 2026). A switch costs about 15 Python frames per level and 100 nested switches would reach the recursion limit of Python 3.12. The parser calls itself recursively and the interpreter's recursion limit differs between versions, so the limit is tested at 100 and 101 levels on 3.12, 3.13 and 3.14. If a supported interpreter cannot parse 100 levels within its own recursion limit, the number is lowered, never the interpreter's limit raised. No code calls `sys.setrecursionlimit`.

## Why

It is Bash decision 016 and Python decision 005 carried over: a fixed limit that is the checker's own, below every interpreter's, so no machine disagrees. The standard already limits control-flow nesting to 3 (FUNC-004), so a real file never comes near 100 expression levels.

## Option for Jon

An explicit stack with no limit, as Markdown does (Markdown decision 010). It removes the limit, and costs a parser written without recursion, which for Java's expression grammar is a much larger rewrite. Not recommended.
