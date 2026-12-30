# Java decision 003. Rule bases

Status: **proposed with the design, 22 December 2026, for Jon. Approved by Jon with the design on 22 December 2026.**

## Decision

Every rule is a class with a `rule_id`, a `profiles` attribute (the letters `A`, `L`, `T` of the catalogue) and one hook, on one of six bases in `javacheck/rules/base.py`. The base owns `check`, which is final, and holds the guards, so a rule cannot forget them.

| Base | A rule writes | The base supplies |
| --- | --- | --- |
| `Rule` | `check_source(source)` | The state guard and the kind guard. For the rules about the bytes, the text, the lines and the path. |
| `TokenRule` | `check_tokens(found, source)` | The same guards, and the tokens and comments. |
| `TreeRule` | `check_tree(unit, source)` | The same guards, and the compilation unit. |
| `NodeRule` | `check_node(node, parents, source)` | `TreeRule`'s guards and an iterative walk over the nodes of the types in `node_types`, in document order. |
| `TypeRule` | `check_type(declaration, enclosing, source)` | `TreeRule`'s guards and a walk over every type declaration, nested and local ones included, with the chain of types around it. |
| `MemberRule` | `check_member(member, enclosing, source)` | `TreeRule`'s guards and a walk over every method, constructor and initialiser, each with the types around it. |

The **state guard** has four states of a file (decision 005): parsed, a form newer than Java 21, not parsed, and not UTF-8. Each rule declares the states it judges; the default is "parsed". STRUCT-001 judges "parsed" and "not parsed", STRUCT-002 judges "parsed" and "newer", LAY-001 and LAY-002 judge "parsed" and "not UTF-8". The **kind guard** makes a rule not applicable to a file of a kind outside its profiles, and to a file with no kind unless the rule's profiles are all three.

A rule that is not one of these six shapes needs a new base, added with its first user and its test. No rule imports another rule module.

## Why

Python has four bases (`Rule`, `TokenRule`, `TreeRule`, `NodeRule`). Java's rules judge two units again and again, the type and the method, so the walk goes in the base, as `CommandRule` does for Bash and `StageRule` for Dockerfile (guide, Level 5). The walks are iterative, so no rule recurses over depth (decisions 001 and 008). The counts of rules on each base are for the rule tasks to settle; the table of families and modules in the design is a proposal.
