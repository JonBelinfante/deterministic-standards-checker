# Markdown decision 014. The two table-of-contents markers are allowed

Status: **decided by Jon Belinfante, 19 December 2026.** It narrows decision B2 of the [standard's decisions](../design/markdown-standard-decisions.md), which banned all raw HTML, and it settles what B2 and B12 left open about `<!-- toc -->`.

## The decision

DIALECT-003 has one exception: a line that holds exactly `<!-- toc -->` or `<!-- tocstop -->`, at the start of the line, is not HTML. The standard is version 4, with 16 rules.

## Why

Jon: the markers are needed, and leaving them out was an oversight. The md-toc tool finds the place of a contents list by them, and this repository's documents carry them (2,435 markers). The ban made about 60 documents fail with no fix that keeps the tool working.

## What the checker does

An HTML block of one line whose text is exactly one of the two markers, at column 1 of the file, is not reported. Everything else is as before: another spelling (`<!-- TOC -->`, `<!--toc-->`), a marker with text after it, an indented marker, a marker in a block quote or a list, a marker inside a paragraph, and a comment of several lines are all findings. The marker names no rule and switches nothing off, so it is no waiver (F5): a test shows that every other finding stays reported behind it.

## The cost

A comment is allowed in two exact forms. The checker does not check that the markers come in pairs, or that a list sits between them. A file with a marker and no contents list passes.

## What changed

The rule (`dialect.py`), its text, why and fix in the rule data, four golden samples with their clauses, three corpus files (a good file, a near-miss and a poor file), the standard, the plugin skills, the changelog and the tests. The freeze records in `.agent/freeze/` are local and were not changed.
