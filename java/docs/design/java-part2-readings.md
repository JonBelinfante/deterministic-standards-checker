# Java Part 2: readings for Jon (28 Dec 2026)

Each reading has the clause author's recommendation, which the orchestrator accepts. Answer "yes" to take them all, or name the numbers to change.

## A. FLOW-008 to FLOW-011

1. FLOW-008: any stray `;` in a type body is a finding (before the first member, after the last, alone), except the `;` that ends an enum's constant list.
2. FLOW-008: `case X: ;` in a colon-form switch group is a finding (an empty statement).
3. FLOW-008: only the named forms count; a `;` after `package` or between two imports is not judged here.
4. FLOW-009: `case null ->` is ignored when deciding whether the labels are all strings or all enum constants; on its own it is not a `default`.
5. FLOW-010: an assignment anywhere else in the condition (call argument, index, arithmetic operand) is a finding, except inside a lambda or class body.
6. FLOW-010: in a `while`, `(a = (b = c)) != null` is not the idiom: both assignments are findings.
7. FLOW-010: extra parentheses round a whole comparison change nothing; it stays exempt.
8. FLOW-011: a name declared with `var` has no written type, so it is not judged (as API-005).
9. FLOW-011: a parenthesised operand `(a) == (b)` is not a simple name; not judged.

## B. Existing families
10. TYPE-001: a same-file class of the name shadows `import java.util.ArrayDeque;`, so the field is not a finding.
11. IMP-004: a blank line inside a comment between two import blocks counts as the one separator.

## C. DOC-006 and DOC-007
12. DOC-007: names are compared as written when both are qualified; a simple name matches a qualified one.
13. DOC-006/007: a tag at the start of a line inside a multi-line `{@code ...}` is literal text, not a tag.
14. DOC-006: tag names are case-sensitive; `@Author` is not the tag.

## D. LAMBDA-005
15. A second `stream()` inside one chain is one more call in the same chain; one finding for the chain.
16. Parentheses are transparent (as FUNC-006); a field access or array index ends the chain.
17. An unqualified `stream()` is a source.

## E. CONC-003 and CONC-004
18. CONC-003: a static field with the wrong type and a non-`new` initialiser is one finding at the name token.
19. CONC-003: only a plain `new SimpleDateFormat(...)` counts as the initialiser (parenthesised, cast, conditional, anonymous subclass are not judged).
20. CONC-003: `SimpleDateFormat[]` is a different type; not judged.
21. CONC-004: a `wait` in a constructor, initialiser block or field initialiser is judged like one in a method; the innermost body decides.

## F. CLS-007, CLS-001, CLS-008
22. CLS-007: a member that only calls itself, or is only used inside another uncalled overload, is reported (the declaration runs to its closing brace).
23. CLS-007: another declaration of the same name is never a use (a private field `size` beside a method `size()` is reported).
24. CLS-007: one finding per name at the first judged overload; an annotation exempts only the member that carries it.
25. CLS-007: a name in a Javadoc `{@link}` is not a use.
26. CLS-007: private members of local classes, anonymous classes and enum constant bodies are judged.
27. CLS-007: each declarator is one field; a private nested type and a record component are not judged; a member's own annotations exempt it.
28. CLS-001: X in `getX`/`isX`/`setX` is any Unicode upper-case letter or a digit; a bare `get`, `is`, `set` counts as an accessor name only with the rest present (the samples follow the amended text).
29. CLS-001: an anonymous class counts as a nested class, so its methods are not added to the holder.
30. CLS-008: nested and local classes are judged on their own `implements` clause; a field with no visibility passes.
