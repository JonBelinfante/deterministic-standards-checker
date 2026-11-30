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
4. **The list grows with each Python release.** A new checker release follows each new Python release. Until then a file with new grammar fails STRUCT-001 on an interpreter that rejects it.

## Evidence

- **Prototype.** A token scanner found all three forms on 25 cases, including near-misses (`except (A, B):`, a variable named `t`, the same text in strings and comments). It gave byte-identical output on Python 3.12.16, 3.13.18 and 3.14.10.
- **False positives.** It flagged nothing in the 3.12 and 3.13 standard libraries (1,246 files). In the 3.14 standard library it flagged three files, and all three genuinely use the new syntax.
- **Tree facts.** Positions, function and class facts, constants, imports and tokens were compared across the three interpreters on 782 files (the 3.12 standard library and the house checkers). There were no differences.

## Why

PRD section 10 and AC1 require the same output on every supported interpreter. Without this decision a file with `t"..."` would fail STRUCT-001 on 3.12 and pass on 3.14.

## Known edge

If a file has a tokenising error as well as a newer form, the scan returns nothing and STRUCT-001 reports the error. This is the same on every interpreter, and it has a test in the plan.
