# Java decision 001. The checker's own lexer and parser

Status: **taken by Jon (Repository decision 010, items 3 and 7, 22 December 2026). The details below are proposed with the design, 22 December 2026, for Jon. Approved by Jon with the design on 22 December 2026.**

## Decision

1. The checker has its own Java lexer and parser, standard library only, in `javacheck/syntax/`. It never compiles, runs, loads or evaluates the file, reads no class path and follows no import (PRD F2, F9, AC12; section 14, Java).
2. It reads **Java 21 without preview features, as one ordinary compilation unit**: every production of chapters 2 to 19 of the Java Language Specification (JLS) 21 that is not preview, including annotations on types, receiver parameters, intersection casts, record and type patterns with guards, sealed types, text blocks and the contextual keywords `var`, `record`, `sealed`, `permits`, `yield` and `when`. `module-info.java` is not accepted: the parser rejects a `module` declaration, whatever the file is called.
3. The six forms that the standard names under STRUCT-002 are recognised by name, so they never look like an ordinary syntax error (decision 005).
4. The tree is plain frozen data classes with no recursive `__eq__` or `__repr__`. Every node holds the index of its first and last token, so its position and its end are read from the token list. A binary expression is one node for each precedence level, holding its operands and operators in order, and an `if` / `else if` chain is one node holding its branches. A 10,000-term concatenation is therefore one node, and the tree is never deeper than the nesting limit (decision 008) times the number of grammar levels.
5. Comments are kept, in order, with their positions and the index of the next token. Javadoc, commented-out code and the suppression markers are read from them.

## Why

PRD section 10 pins the parser inside the binary, and a compiler would make the verdict depend on a Java installation (Repository decision 010, item 7). The standard library has no Java parser. Python's own `ast` is not an option, as for Markdown (Markdown decision 001). The flat chain nodes keep the tree shallow, so rules and tests need no deep recursion, which differs between interpreters.

## Consequence

The parser is the largest and riskiest part of the build. With no compiler to check it against (decision 007), it is proved by JLS-derived tests, a corpus, and the real files, and the test strategy says what that cannot prove.
