# Markdown decision 003. The rule bases

Status: **proposed with the design, 17 December 2026, for Jon. Not approved.**

## Decision

Three bases, in `markdowncheck/rules/base.py`. Each owns `check`, marked `@final`, so the guards cannot be forgotten.

| Base | A rule writes | The base supplies | Rules |
| --- | --- | --- | --- |
| `Rule` | `check_source(source)` | The encoding guard: not applicable to a file that is not UTF-8, unless the rule sets `judges_unparsed` | FILE-001, FILE-002, FILE-004 |
| `TreeRule` | `check_tree(document, source)` | `Rule`'s guard, for rules that judge the whole document | FILE-003, HEAD-001 to HEAD-004 |
| `NodeRule` | `check_node(node, parents, source)` | `TreeRule`'s guard and the walk over every node of the kinds in `node_types`, blocks and inlines, in document order | DIALECT-001 to DIALECT-005, BODY-001 to BODY-004 |

`judges_unparsed` is set by FILE-001 and FILE-002 only (standard decision A7).

The walk uses an explicit stack, never recursion, so a deeply nested file cannot raise `RecursionError` (decision 010).

## Why

PRD F2 (rules are functions over the tree), F6 (construct-level and file-level rules) and section 11 (a rule with nothing to check is not applicable, and a file that cannot be parsed is judged only by rules on raw text) are met by the guards in the bases. These are Python's bases less `TokenRule`, since Markdown has no tokens. `NodeRule` covers blocks and inlines alike, because DIALECT-003 judges both HTML blocks and inline HTML, and a rule should not need two hooks. `rule_skeleton` is given these three names.

## Option not recommended

Separate `BlockRule` and `InlineRule` bases. They would split DIALECT-003 across two hooks for no gain.
