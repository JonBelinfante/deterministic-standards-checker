# Java decision 008. The nesting limit

Status: **decided by Jon on 23 December 2026 (Q97, Q99 and Q101).**

## Decision

The parser counts its own nesting: a block, a parenthesis, an argument list, a lambda, an anonymous or nested class, a generic argument list, an array initialiser and a conditional operand each add one level. A file that nests **more than 64 levels** (the 65th level is refused) fails STRUCT-001 at line 1, column 1, as a syntax error does. Binary expressions, `if` / `else if` chains and member chains (`a.b().c()`) are parsed in loops and add no level, so a long concatenation or a long chain is never refused.

Some constructs count for more than one level, because they cost more Python frames per level: a `switch` (statement or expression) counts as two levels (Q97) and an anonymous class body as three (Q99). The measured limits, in levels of the construct itself, are about 63 for parentheses, calls, generic arguments, member classes, lambdas, array initialisers and indexes, 62 for blocks, `try` and `for`, 31 for local classes, switches and conditional operands, and 15 to 21 for anonymous classes.

The parser calls itself recursively and the interpreter's recursion limit differs between versions, so every construct is tested at its limit and one level over, with the caller already 300 Python frames deep, on 3.12, 3.13 and 3.14 (Q101). The entry point turns a `RecursionError` into the nesting error, so no input can raise. If a supported interpreter cannot parse a file within its own recursion limit, the number is lowered, never the interpreter's limit raised. No code calls `sys.setrecursionlimit`.

## Why

It is Bash decision 016 (64 levels) and Python decision 005 carried over: a fixed limit that is the checker's own, below every interpreter's, so no machine disagrees. A limit of 100 left too little room: a file at 99 levels used about 920 of Python's 1,000 frames, so a caller 80 frames deep could change the verdict. 64 leaves a margin of more than 300 frames. The standard already limits control-flow nesting to 3 (FUNC-004), so a real file never comes near 64 expression levels.

## Option for Jon

An explicit stack with no limit, as Markdown does (Markdown decision 010). It removes the limit, and costs a parser written without recursion, which for Java's expression grammar is a much larger rewrite. Not recommended.
