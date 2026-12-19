# Markdown decision 008. Carriage returns and line structure

Status: **proposed with the design, 17 December 2026, for Jon. Not approved.** The precedents do not settle this, so it is Jon's choice.

## The question

The standard's C1 counts lines by LF only: a CR does not start a new line. CommonMark ends a line at a CR as well. A file with a CR always fails FILE-002, but the other rules still judge it, so the parser must choose a line structure for it.

## Recommendation

Before parsing, each CR that is directly before an LF is removed. A lone CR stays in the text as an ordinary character of its line. The parser therefore sees the same lines that positions are counted in (C1), and a CR LF file is judged by every other rule exactly as its LF copy would be.

## Why

PRD section 10 requires explicit handling of line endings, and AC4 a documented, tested rule for them; this is that rule for the parser. It matches C1 and Python's precedent (carriage returns reported by LAY-002 and removed, so one fault does not hide others). A lone CR is rare, and such a file fails FILE-002 whatever the other rules say. cmark will read such a file differently; decision 007 lists it as a known difference.

## Option not recommended

Parse a lone CR as a line ending and map positions back to LF lines. The tree would match a renderer, but positions would need a second line table, for files that fail anyway.
