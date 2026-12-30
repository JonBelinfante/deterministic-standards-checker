# Java decision 005. A file that does not parse

Status: **decided by Jon. The table was proposed with the design on 22 December 2026 and approved with it (Q69, Q70, Q71). Amended on 23 December 2026 on Q117, Q118, Q119 and Q121. Amended in part on 30 December 2026 by Java decision 020: a `module-info.java` that reads as a module declaration is a fifth state, judged by LAY-001 (and STRUCT-002 for a newer form), and the words "or the file is a `module-info.java`" in the row "Not parsed" no longer hold.**

## The tension

PRD section 11 says that for a file that cannot be parsed "the rules that need a syntax tree have nothing to apply to, and rules that work on raw text still run". The approved STRUCT-001 says that a file that does not parse "fails here and gets no other findings", and the standard repeats it ("judged by STRUCT-001 only"). Repository decision 010 says section 11 already covers this, and it does not. Python had the same difference and Jon settled it on 2 December 2026 for the standard's wording (Python decision 005); Jon settled it the same way for Java (Q69), with one exception: LAY-001 reads the raw bytes, so it judges every file (Q117, Q121).

## Decision

A file is in one of four states, and each state has the rules it is judged by.

| State | What decides it | What is judged |
| --- | --- | --- |
| Parsed | The bytes are UTF-8 and the parser returns a compilation unit. | Every rule of the file's kind. |
| Newer form | The parser meets one of the forms of STRUCT-002, found by name (an unnamed `_` variable or pattern, a string template, a compact source file, `import module`, a statement before `super(...)` or `this(...)`, a primitive type in a pattern, `instanceof` or `switch`), and the file has no other syntax error. | STRUCT-002 and LAY-001. Each form is a finding at its own position (Q119), so a file with several forms has several findings; the position of each form is in the standard's position table. STRUCT-001 is not applicable, because the file did not fail as a syntax error. |
| Not parsed | The bytes are UTF-8, and the lexer or parser reports an error or a limit (decision 008), or the file is a `module-info.java`. A file with a newer form and another syntax error is in this state (Q118). | STRUCT-001 and LAY-001, STRUCT-001 at line 1, column 1, with a detail that names the kind of error and no line. STRUCT-002 reports nothing. |
| Not UTF-8 | The bytes are not valid UTF-8. | LAY-001 and LAY-002, judged on the bytes. STRUCT-001 and every other rule are not applicable, because there is no text to parse. |

LAY-001 judges every file, whether or not it parses (Q117, Q121). LAY-002 judges a parsed file and a file that is not valid UTF-8, and LAY-003 to LAY-006 judge a parsed file only (Q121).

A byte order mark is removed and reported by LAY-001 only, and a CR LF is read as one line end, so neither hides a fault. A control character other than LF, CR and tab, and a bidirectional-override character, found outside a comment or literal, is a lexical error (STRUCT-001), as a Java compiler also refuses it. Inside a comment or a literal it is accepted by the lexer and reported by LAY-006.

## Four known gaps in the newer-form state (Q119)

Jon decided on 23 December 2026 that these stay, with no golden sample:

1. A file refused on the spot (a statement before `super(...)`, `import module`, or a compact source file) that also has a later syntax error is still classed as a newer form, not as not parsed. This differs from the rule of Q118.
2. Two kinds of form that the grammar refuses (and so cannot be reported where they stand) report only the first kind.
3. A second string template is not reported, because the lexer stops at the first.
4. `g(_)`, `_` as a call argument, is classed as not parsed, not as a newer form.

The parser change that reports each form at its own position (`Parsed.newer_reports`, `Refusal.reports`, `newer.find_all_in_tokens` and `newer.as_java21`) stands (Q119).

## Why

Without the "not UTF-8" row, LAY-001's clause "valid UTF-8" could never fail on a file, because the file would also fail to parse and be judged by STRUCT-001 only, and AC6 would have no failing sample for it. The "newer form" row gives AC24 (the same result on every interpreter) a rule of its own, as Python's STRUCT-002 does. The standard's preamble was reworded on Q71 to say that newer syntax fails STRUCT-002 only, which keeps one rule for each cause. A byte order mark can sit on a file that does not parse, and LAY-001 reports it all the same, because the decision of whether the bytes are valid does not depend on the syntax.

## Options for Jon

1. **This table (decided).**
2. A "newer form" file fails STRUCT-001 and STRUCT-002 both. It contradicts "gets no other findings" in STRUCT-001's text.
3. A "not UTF-8" file fails STRUCT-001 as well as LAY-001. It leaves LAY-001 with the same sample problem, and gives two findings for one fault.
