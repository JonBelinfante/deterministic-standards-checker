# Markdown decision 015. YAML front matter is allowed

Status: **decided by Jon Belinfante, 19 December 2026.** It reverses the decision of 18 December 2026 that YAML front matter stays a fault (DIALECT-001), and it settles A10 for files that Claude Code and static-site tools read.

## The decision

A file may open with front matter. The standard is version 5, with 16 rules and no change to any rule text.

## Why

Jon: the rules were too tight for the repository's own Markdown. The 14 agent definitions and the 11 skill files cannot work without front matter, because Claude Code reads their name, tools and description from it. Blog posts and documentation sites use it too. The ban left 25 files that could never conform.

## What the checker does

A file opens with front matter when its first line is exactly `---`, its second line has text and is not `---`, and a later line is exactly `---`. The lines from the first to that one are read as blank lines before the Markdown is parsed, so they are no heading, no thematic break and no paragraph, and every later line keeps its number. The title after them is the first block (HEAD-001). The byte rules (FILE-001 to FILE-004) still judge those lines, because they read the file as written.

Not front matter: an opening `---` with no closing `---`; a blank second line; two `---` lines in a row; settings after the first line of the file. Each is read as CommonMark reads it, so the lines under a title are a setext heading and DIALECT-001 reports them.

## The cost

The checker does not read YAML and never judges what the front matter says. A file that opens with a rule, some text and another rule is read as front matter and not as a setext heading, which is rare and, when intended, almost always front matter. `---` with a closing `...` is not recognised.

## What changed

`syntax/front_matter.py` and its call in `syntax/parse.py`; the golden samples and clauses of DIALECT-001 (the front-matter sample moved from fail to pass, three failing samples added) and HEAD-001 (the same); three corpus files; the tests; the standard, the plugin skill, the changelog and the definition of done. The finding text and the fix of DIALECT-001 are as before. The freeze records in `.agent/freeze/` are local and were not changed.
