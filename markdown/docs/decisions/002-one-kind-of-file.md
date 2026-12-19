# Markdown decision 002. One kind of file, and no declaration

Status: **proposed with the design, 17 December 2026, for Jon. Not approved.** Jon decided the substance as standard decision A4 on 17 December 2026; this note records how the design applies it.

## Decision

1. There is one kind of Markdown file. Nothing in a file declares a kind, and the checker never infers one (PRD constraint "the caller chooses the binary").
2. The catalogue, the rule base and the rule data carry **no profiles**. `catalogue.py` and `rules/base.py`, copied from the Python skeleton, lose their profile letters, `check_profiles`, `applies_to` and the profile guard. The flavour record's `rule_scope_keys` is `[]`, and `kind_pattern` is `null`.
3. **The verdict has no `profile` field** for a file. Python's per-file `profile` (its JSON field and its place in the text form) is removed. The verdict contract of PRD section 11 does not name it, so the shared contract is unchanged.
4. F7 and AC23 are recorded as **not applicable**.

## Why

Markdown's only comment syntax is HTML, which DIALECT-003 bans, so a file has nowhere to put a declaration without breaking the dialect (A4). A `profile` field that is always empty would be a value with no meaning.

## Conflict to note

The Product Requirements Document (PRD) is not amended (A2). F7 says a file declares its own kind. Not applicable rests on the draft amendment, `docs/design/markdown-prd-amendment-draft.md`, item 4, which Jon decides at sign-off. Dockerfile also records F7 as not applicable, for another reason (its target is inferred).

## Option not recommended

Keep a `profile` field set to a fixed word such as `document`. It changes nothing a reader needs.
