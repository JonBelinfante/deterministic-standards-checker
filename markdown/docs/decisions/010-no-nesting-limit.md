# Markdown decision 010. Deep nesting: no limit, no recursion

Status: **proposed with the design, 17 December 2026, for Jon. Not approved.** The precedents do not cover this, so it is Jon's choice.

## The question

The hand-written parsers of Bash, Compose and Dockerfile refuse nesting beyond 64 levels, and the file then fails their parse rule. This standard has no parse rule: every UTF-8 text is a CommonMark document (A7), and a new rule is not the design's to add.

## Recommendation

No nesting limit. The parser keeps its open blocks and its brackets on explicit stacks, and no function of the checker recurses over the depth of the input, so a file of 10,000 nested block quotes, list items or brackets is parsed and judged. Hostile size or shape is bounded by the five-second limit per file, which gives exit 3 and no verdict (PRD section 10). `tests/test_limits.py` proves both.

## Why

A file then always gets a verdict unless it is too slow, which is the PRD's only allowed failure of that kind. CommonMark's own algorithms are written with stacks, so nothing is lost.

## Option not recommended

A limit of 64 that gives exit 3. It would refuse a verdict on a valid document, with no rule to name, where the deadline already protects the run.
