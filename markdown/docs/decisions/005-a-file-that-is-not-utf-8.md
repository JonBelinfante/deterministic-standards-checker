# Markdown decision 005. A file that does not parse

Status: **proposed with the design, 17 December 2026, for Jon. Not approved.** Jon decided the substance as standard decision A7 on 17 December 2026; this note records how the design applies it.

## Decision

1. Every UTF-8 text is a CommonMark document, so the only file that does not parse is one that is not UTF-8. There is no parse rule.
2. Such a file fails FILE-001 at 1:1. FILE-002 is still judged, on the bytes. Every other rule is not applicable to it.
3. A byte order mark is removed before parsing and reported by FILE-001 alone.
4. In the parser, the result for such a file has `error` set to `encoding` and no document. The base classes make every rule not applicable to it except the two that set `judges_unparsed`.

## Why

PRD section 11 says that for a file that cannot be parsed the rules that work on raw text still run. FILE-002 is a byte rule and runs. FILE-003 needs the fenced code blocks, so it needs a tree. FILE-004 could be judged on bytes, but A7 makes it not applicable, which Jon decided with the standard. This follows PRD section 11 more closely than Python, where a file that does not parse gets STRUCT-001 only.

## Open for the clause author

The column of FILE-002's finding in a file that is not UTF-8 is not settled by C2, which counts code points of a decoded line. See the delivery plan's readings.
