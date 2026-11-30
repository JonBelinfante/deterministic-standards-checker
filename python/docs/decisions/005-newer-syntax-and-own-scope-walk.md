# Python decision 005. Syntax newer than 3.12 is found from the tokens, and scopes use the checker's own walk

<!-- toc -->

- [Decision](#decision)
- [Evidence](#evidence)
- [Why](#why)
- [Known edge](#known-edge)

<!-- tocstop -->

Status: **agreed by Jon, 30 November 2026.** Tested by a prototype on the same day.

## Decision

1. **STRUCT-002 names three forms.** A file that uses type-parameter defaults (`def f[T=int]()`), template strings (`t"..."`) or `except A, B:` without parentheses fails STRUCT-002 on every interpreter. The tree rules are then not applicable, as for STRUCT-001.
2. **The forms are found from the tokens, before the parser runs.** On Python 3.12 and 3.13 a template string is a name directly followed by a string. On 3.14 it has its own token type. The third form has the same syntax tree as the parenthesised form, so only the tokens can tell them apart.
3. **The scope rules use the checker's own walk of the syntax tree.** They never use `symtable`, because Python 3.14 gives annotations their own scope and 3.12 does not.
4. **A file with a newer form has no tokens and no tree for the rules.** Its tokens differ between interpreters (Python 3.14 has template-string tokens, and 3.12 and 3.13 do not), so a rule that read them could give a different result. Only the byte rules and the rules on the declaration and the newer form judge such a file. Found by the digest test of task S-9.
5. **The list grows with each Python release.** A new checker release follows each new Python release. Until then a file with new grammar fails STRUCT-001 on an interpreter that rejects it.

## Evidence

- **Prototype.** A token scanner found all three forms on 25 cases, including near-misses (`except (A, B):`, a variable named `t`, the same text in strings and comments). It gave byte-identical output on Python 3.12.16, 3.13.18 and 3.14.10.
- **False positives.** It flagged nothing in the 3.12 and 3.13 standard libraries (1,246 files). In the 3.14 standard library it flagged three files, and all three genuinely use the new syntax.
- **Tree facts.** Positions, function and class facts, constants, imports and tokens were compared across the three interpreters on 782 files (the 3.12 standard library and the house checkers). There were no differences.

## Why

PRD section 10 and AC1 require the same output on every supported interpreter. Without this decision a file with `t"..."` would fail STRUCT-001 on 3.12 and pass on 3.14.

## Limits and error positions (added at task S-6)

Measured on 30 November 2026 by breaking 400 standard-library files in 1,312 seeded ways and comparing Python 3.12.16, 3.13.18 and 3.14.10.

- **Limits of the checker.** Python's own limits differ: a chain of additions parses to about 9,996 terms on 3.12 and 3.13, and to about 95,000 on 3.14. So the checker applies limits of its own, from the tokens, below the lowest of them: 100 brackets deep, 50 indents deep, 5,000 tokens in a logical line, 1,000 `elif` clauses and 4,000 digits in an integer. A file over a limit fails STRUCT-001 on every interpreter.
- **Position of a syntax error.** The column of a syntax error differed by one or two characters in 4 of the 1,312 cases, one line differed (962 on 3.12, 261 on 3.13 and 3.14), and tokenizer positions differed by whole lines. So a file that the parser rejects is reported at line 1, column 0 (Jon, 30 November 2026). The checker's own limit and null-byte errors keep their position, because the checker finds them itself and they are the same on every interpreter.
- **The tokenizer of 3.12.16** raised a `SystemError` for one broken file. The checker treats it as a tokenising error.

- **Regular expressions.** A fuzz run of 230,000 random patterns on 3.12, 3.13 and 3.14 found one difference: `\z` is an escape in 3.14 and an error before it. So `regex.compiles` treats `\z` as a pattern that does not compile, on every interpreter. The depth at which `re` runs out of stack also differs, so a pattern that nests parentheses more than 100 deep does not compile either.

## Known edge

If a file has a tokenising error as well as a newer form, the scan returns nothing and STRUCT-001 reports the error. This is the same on every interpreter, and it has a test in the plan.
