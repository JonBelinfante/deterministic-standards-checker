# Java decision 019. The order of imports differs from google-java-format

Status: **decided by Jon on 30 December 2026**, in the audit of the checker against its design and the constitution. No rule changes.

## Decision

JAV-IMP-004 stays as approved: all other imports first, then all static imports, one blank line between the two blocks, each block in ASCII order. google-java-format puts the static imports first. A file laid out by that formatter, with both kinds of import, fails IMP-004. The solution design's scope is corrected: it no longer says that the layout of a file belongs wholly to google-java-format, and names IMP-004 as the exception.

## Why

- The rule was approved with this order, and its samples, its freeze and the validation on real files rest on it.
- The fix text of IMP-004 already says that the order of google-java-format differs and that the imports are sorted by hand.
- Changing the order would change the rule's text and behaviour. It needs the standard-drafter, Jon's approval, new samples, a new freeze and a changelog entry.

## What it costs

A team that runs google-java-format and this checker must sort imports by hand, or fix them after the formatter, because the two disagree on where the static imports go.

## What would end the exception

A later version may change IMP-004 to the formatter's order. That is a change of the rule's text, and it needs Jon's approval.
