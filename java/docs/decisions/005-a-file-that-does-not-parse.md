# Java decision 005. A file that does not parse

Status: **proposed with the design, 22 December 2026, for Jon. Not approved. It rests on the standard's STRUCT-001 text, and it records a tension with PRD section 11.**

## The tension

PRD section 11 says that for a file that cannot be parsed "the rules that need a syntax tree have nothing to apply to, and rules that work on raw text still run". The approved STRUCT-001 says that a file that does not parse "fails here and gets no other findings", and the standard repeats it ("judged by STRUCT-001 only"). Repository decision 010 says section 11 already covers this, and it does not. Python had the same difference and Jon settled it on 2 December 2026 for the standard's wording (Python decision 005); this decision follows that.

## Decision

A file is in one of four states, and each state has the rules it is judged by.

| State | What decides it | What is judged |
| --- | --- | --- |
| Parsed | The bytes are UTF-8 and the parser returns a compilation unit. | Every rule of the file's kind. |
| Newer form | The parser meets one of the six forms of STRUCT-002, found by name (an unnamed `_` variable or pattern, a string template, a compact source file, `import module`, a statement before `super(...)` or `this(...)`, a primitive type in a pattern, `instanceof` or `switch`). | STRUCT-002 only, at the first token of the first form. STRUCT-001 is not applicable, because the file did not fail as a syntax error. |
| Not parsed | The bytes are UTF-8, and the lexer or parser reports an error or a limit (decision 008), or the file is a `module-info.java`. | STRUCT-001 only, at line 1, column 1, with a detail that names the kind of error and no line. |
| Not UTF-8 | The bytes are not valid UTF-8. | LAY-001 and LAY-002 only, judged on the bytes. STRUCT-001 and every other rule are not applicable, because there is no text to parse. |

A byte order mark is removed and reported by LAY-001 only, and a CR LF is read as one line end, so neither hides a fault. A control character other than LF, CR and tab, and a bidirectional-override character, found outside a comment or literal, is a lexical error (STRUCT-001), as a Java compiler also refuses it. Inside a comment or a literal it is accepted by the lexer and reported by LAY-006.

## Why

Without the "not UTF-8" row, LAY-001's clause "valid UTF-8" could never fail on a file, because the file would also fail to parse and be judged by STRUCT-001 only, and AC6 would have no failing sample for it. The "newer form" row gives AC24 (the same result on every interpreter) a rule of its own, as Python's STRUCT-002 does, and the standard's preamble says newer syntax fails "under STRUCT-001 and STRUCT-002", which the STRUCT-001 text forbids; one rule per cause is the simplest reading.

## Options for Jon

1. **This table (recommended).**
2. A "newer form" file fails STRUCT-001 and STRUCT-002 both, as the preamble reads. It contradicts "gets no other findings" in STRUCT-001's text.
3. A "not UTF-8" file fails STRUCT-001 as well as LAY-001. It leaves LAY-001 with the same sample problem, and gives two findings for one fault.
