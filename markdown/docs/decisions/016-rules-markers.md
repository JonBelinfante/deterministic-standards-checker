# Markdown decision 016. The markers of a generated table of rules are allowed

Status: **decided by Jon Belinfante, 19 December 2026.** It extends decision 014 (the two table-of-contents markers) in the same way.

## The decision

DIALECT-003 has two more exceptions: a line that holds exactly `<!-- rules:begin NAME -->` or `<!-- rules:end NAME -->`, starting at the first column, where NAME is capital letters and hyphens. The standard is version 6, with 16 rules.

## Why

Jon, shown that the four released flavours' approved standards fail on them (160 findings): the markers must be there. The standards generator of each flavour (`standard_docs`) finds the table of a rule family by them. Without the exception, the five standards of the repository could never conform, and the alternative was to change four released flavours' generators and approved texts.

## What the checker does

An HTML block of one line that is exactly one of the four markers, at column 1 of the file, is not reported. NAME must have at least one character, all of them `A` to `Z` or `-`. A lower-case name, a name with a digit or a space, no name, text beside the marker, an indented marker, a marker in a block quote or list, and a marker inside a paragraph are all findings, as before. The markers name no rule and switch nothing off, so they are no waiver (F5): a test shows that every other finding stays reported behind them.

## The cost

Four exact comments are allowed. The checker does not check that a begin has an end or that a table sits between them.

## What changed

The rule (`dialect.py`), its text, why and fix, three golden samples with their clauses, three corpus files, the tests, the standard, the plugin skill, the changelog and the definition of done. The freeze records in `.agent/freeze/` are local and were not changed.
