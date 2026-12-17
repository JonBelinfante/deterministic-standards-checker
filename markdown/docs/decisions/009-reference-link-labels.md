# Markdown decision 009. Matching reference link labels without Unicode data

Status: **proposed with the design, 17 December 2026, for Jon. Not approved.** The precedents do not settle this, so it is Jon's choice.

## The question

DIALECT-004 bans link reference definitions, but a file that has one is still judged by the other rules. Whether `[text][label]` or `![alt][label]` is a link or an image decides whether BODY-003 judges it and whether a URL in it is "outside a link" for BODY-004. CommonMark matches labels after Unicode case folding, which standard decision A5 rules out.

## Recommendation

The parser resolves reference links and images, and matches a label to a definition after collapsing runs of spaces, tabs and line endings to one space, trimming them at the ends, and **folding the ASCII letters A to Z only**. Every other character is compared exactly.

## Why

It is identical on every interpreter. It differs from CommonMark only for a label with non-ASCII letters in different case, and every file it can differ on already fails DIALECT-004, so the result of the file never changes; at most a BODY-003 or BODY-004 finding is added or lost in a file that fails anyway. cmark differs on such labels, and decision 007 lists that as a known difference.

## Options not recommended

- `str.casefold()`: Unicode data, which varies between Python 3.12 and 3.14 (A5).
- Not resolving reference links at all: then `![](x.png)` written by reference would never be an image, and a URL in a reference link's text would be a bare URL, for many more files.
