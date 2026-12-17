# Markdown decision 001. The checker's own CommonMark parser

Status: **proposed with the design, 17 December 2026, for Jon. Not approved.**

## Decision

1. The checker parses Markdown with its own parser, `markdowncheck/syntax/`, written with the standard library only. The standard library has no Markdown parser (`docs/design/sources/python-markup-modules.txt`), and no third-party parser may be used (PRD section 10, constraint 7 of `CLAUDE.md`).
2. It follows CommonMark 0.31.2 (standard decision A1). It builds the **whole block structure**: ATX and setext headings, thematic breaks, indented and fenced code, the seven HTML block conditions, link reference definitions, paragraphs, block quotes, list items and lists. Every banned construct is recognised by CommonMark's own conditions, so the checker judges the document a renderer shows.
3. Of the inlines it builds only what a rule needs: backslash escapes, code spans, autolinks, raw inline HTML, links and images (inline and reference), and text. It does **not resolve emphasis**. Code spans, autolinks, raw HTML and links take precedence over emphasis in CommonMark, so emphasis never changes what these rules see, and the standard says emphasis does not hide text. Leaving it out removes the only use of Unicode punctuation and white space classes in the specification. Entities are left as written.
4. **No Unicode data** (standard decision A5). No module imports `unicodedata`. The modules that read a file's text (`syntax/`, `sources`, `standard`, `outline` and `rules/`) use explicit ASCII sets from `syntax/ascii.py`, which also holds the one fold of letter case (A to Z only). They do not call `str.splitlines`, `casefold`, `lower`, `upper`, `isspace`, `isalpha`, `isalnum`, `isdigit`, `isdecimal`, `isnumeric`, `isprintable`, `title`, `swapcase` or `capitalize`, nor `split`, `strip`, `lstrip` or `rstrip` with no argument. Lines are split on `"\n"` only. `re` is allowed only inside `syntax/`, and every pattern is compiled with `re.ASCII`. `tests/test_architecture.py` enforces all of this. The catalogue, verdict and command line read only the checker's own data and arguments, so the string-method ban does not reach them.
5. Columns are Unicode code points of the decoded line, counted from 1, as the standard's C2 says. The parser records, for each line of a paragraph or code block, the column its content starts at after container markers, so an inline position maps back to the file.

## Why

PRD F2 requires a syntax tree. A Markdown file always parses, so the risk is not a parse failure but a tree that differs from what a renderer shows; following the specification's own conditions, and checking them against cmark (decision 007), keeps the tree honest. Unicode data differ between Python 3.12 and 3.14, and PRD section 10 requires identical output on every supported interpreter.

## Precedent

Bash, Compose and Dockerfile have their own parsers; Python wraps `ast` because the standard library parses Python. The guide's default for a new flavour is the checker's own parser.

## Cost

A full block parser is the largest piece of this flavour (delivery plan, phase 1).
