# Markdown decision 007. cmark 0.31.2 as the independent oracle

Status: **proposed with the design, 17 December 2026, for Jon. Not approved.** Jon chose the oracle as standard decision A8 on 17 December 2026; where and how it runs is proposed here.

## Decision

1. `markdown/tools/compare_cmark.py` (a development tool, not part of the checker) runs `cmark --to xml --sourcepos` and the checker's parser on the same files and compares a projection of the two trees:
   - every block: its kind, heading level, list type, and the line and column of its start, with the marker character read from the source at that place (so a setext heading, an indented code block, a tilde fence and a `*` bullet are told apart);
   - every inline of the kinds the rules read (code span, autolink, inline HTML, link, image, text), in order, with emphasis nodes removed and adjacent text joined.
2. Its inputs are the comfort files, the corpus, the golden samples, and the 652 examples of the CommonMark 0.31.2 specification.
3. **The specification's examples are CC BY-SA 4.0 and are never committed**, nor copied into a test. They are downloaded by hand into `markdown/.oracle/`, which git ignores. Their SHA-256 and the cmark version are pinned in `markdown/tools/oracle-pins.json`, and the tool refuses (exit 3) when either differs.
4. Known differences are listed in the tool, each with its reason, for example labels with non-ASCII letters (decision 009) and files with a lone CR (decision 008). Any other difference fails.
5. It runs as `make py-reference`, by hand and in `make py-release`. **It is not run in CI** in version 1, because CI would have to build cmark from its tag.

## Why

PRD section 10 says parsers are part of the checker and pinned; an outside reference is the evidence that this one reads CommonMark as the specification does, and AC1 and AC4 rest on that tree. The guide asks for an independent oracle. cmark is the reference implementation of the specification at the matching tag. Running it by hand and in the release gate follows Compose's `py-reference`. The unit tests of the tool use cmark output written by hand, so the suite needs neither cmark nor the specification.

## Needs Jon

cmark 0.31.2 installed, and the specification's `spec.json` downloaded into `markdown/.oracle/`. No agent may fetch them.
