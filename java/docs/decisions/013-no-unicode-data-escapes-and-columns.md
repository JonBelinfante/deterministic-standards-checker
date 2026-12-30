# Java decision 013. No Unicode data, Unicode escapes and columns

Status: **ASCII identifiers (A3), the translation of `\uXXXX` (A4) and the line ends (C8) were taken by Jon, 21 December 2026. The rest is proposed with the design, 22 December 2026, for Jon. Approved by Jon with the design on 22 December 2026.**

## Decision

1. **No Unicode data.** Nothing in the package asks the interpreter what a character is. `unicodedata` is not imported. In the modules that read a file's text (`syntax/`, `sources.py`, `standard.py` and `rules/`) the string methods that read Unicode data are banned: `splitlines`, `casefold`, `lower`, `upper`, `isspace`, `isalpha`, `isalnum`, `isdigit`, `isdecimal`, `isnumeric`, `isidentifier`, `isprintable`, `title`, `swapcase`, `capitalize`, and `split`, `strip`, `lstrip` or `rstrip` called with no argument. Lines are split by `syntax/decode.py` on CR, LF and CR LF only, as the JLS does, never with `splitlines`, which also splits on `\x0b`, `\x0c`, `\x1c` to `\x1e`, `\x85`, U+2028 and U+2029. Letter case is folded only by `syntax/ascii.py` (A to Z), for the suppression markers of CMT-003. `re` is used only inside `syntax/`, always with `re.ASCII`.
2. **Identifiers.** The lexer reads an identifier as a start of `$`, `_`, an ASCII letter or **any code point from U+00A0 up** (U+0080 to U+009F are control characters: the lexer refuses one outside a comment or literal as the parse error `control`, so the file fails STRUCT-001 alone; Jon, Q84, 23 December 2026), followed by the same or ASCII digits. It needs no table of letters, and a non-ASCII identifier parses and is then a NAME-008 finding, as the rule says. A non-breaking space or another code point from U+0080 up in the place of a space is lexed as part of an identifier, so the file may fail STRUCT-001 or NAME-008, deterministically.
3. **Unicode escapes.** `syntax/escapes.py` translates `\uXXXX` before the lexer reads tokens, as JLS 3.3 says (an odd run of backslashes before the `u` is not an escape; any number of `u` is allowed; four hexadecimal digits follow). Each translated character keeps the raw offset it came from. A malformed escape is a lexical error (STRUCT-001). LAY-007 reports at the backslash of the raw text.
4. **Columns.** Lines and columns count the code points of the raw line (not the translated text), from 1, with a tab as one code point (standard, "How findings are reported"). A byte order mark is not counted.
5. **Numbers.** The value of a numeric literal is computed with whole numbers only. No code calls `float`, and a literal longer than 64 characters is a limit error (STRUCT-001).

## Why

It is Markdown decision 001 carried over, and the reason NAME-008 exists: the verdict must not depend on the Unicode data of the interpreter (standard, "No dependence on the environment"). The architecture test enforces the list. Accepting every code point from U+0080 as part of an identifier is what lets NAME-008 find a non-ASCII name instead of the lexer refusing the file.

## Option for Jon

Refuse a code point from U+0080 up outside a comment or literal at the lexer (STRUCT-001). NAME-008 could then never fire on a name, and a file with a non-ASCII name would be told only that it does not parse. Not recommended.
