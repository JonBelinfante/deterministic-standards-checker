# Draft: the Markdown flavour, and the PRD amendment it needs

Status: **agreed by Jon and applied on 18 December 2026 as PRD v1.8 and [Repository decision 009](../../../docs/decisions/009-markdown-flavour.md).** The text below is the draft as it stood. The Product Requirements Document (PRD) is unchanged. On approving the Markdown standard on 17 December 2026, Jon decided not to amend the PRD now: the build rests on this draft, and he decides at sign-off whether to apply it (A2). If he agrees, this becomes a repository decision in `docs/decisions/` (in the form of Repository decision 006) and the PRD becomes version 1.8. It depends on decisions A1, A2, A4, A7 and A10 in [markdown-standard-decisions.md](markdown-standard-decisions.md).

## Why an amendment is needed

- **Section 8** names five independent binaries: Bash, Dockerfile, Compose, Python and Java. Markdown is not one of them.
- **Section 14** gives the specifics of each flavour beyond Bash. It has no Markdown part, and Markdown needs one: its own parser, a narrowed dialect, and no declared kind of file.
- **Section 1** says the checker judges whether *code* is written to a house standard. A Markdown file is documentation, so the amendment says that the word covers it for this flavour.

## Proposed decision

1. **A Markdown flavour is built**, as a dry run of the agent-built method, with the names Jon chose: package `markdowncheck`, rule prefix `MKD-`, file suffix `.md`, release tag `markdown-vX.Y.Z`, plugin `markdown-standard`.
2. **The checker needs Python 3.12 or later** (decided by Jon, 17 December 2026) and uses the standard library only.
3. **It judges CommonMark 0.31.2, narrowed** to ATX headings, backtick fences, no raw HTML, no link reference definitions and no GFM tables. Each banned construct fails under its own rule.
4. **One kind of file.** There is no declaration line, and F7 is recorded as not applicable, because Markdown's only comment syntax is HTML, which the dialect bans.
5. **AC14 is not applicable.** The checker is Python, outside the Markdown standard.
6. **Every `.md` file is in scope**, issue and pull-request templates and `LICENSE.md` included, and files of other types are not covered (A10, decided by Jon, 17 December 2026). The caller chooses the files, and the checker never reads a file's name.

## PRD changes

| PRD place | Change |
| --- | --- |
| Header and amendment notes | Version 1.8, with the date Jon agrees. |
| Section 1 | "Later flavours" adds Markdown. One sentence: for the Markdown flavour, "code" means the Markdown source of a document. |
| Section 8 | "Six independent binaries", adding Markdown. Language of implementation: the Markdown checker needs Python 3.12 or later. |
| Section 14 | A new "Markdown" part: the files judged (every `.md` file; no other type); the baseline (CommonMark 0.31.2, narrowed); the parser (its own, standard library only, never rendering the file); no rule depends on the interpreter's Unicode data, so the output is identical on every supported interpreter; one kind of file, so F7 does not apply; HTML, comments included, is banned, which also bans inline waivers written as comments (F5). The heading becomes "Dockerfile, Compose, Python and Markdown checker specifics". |
| Section 16 | AC14 records that it does not apply to the Markdown checker. |
| Section 18 | One decision: the Markdown checker. |

No other section changes. Section 10 already requires a Python flavour to give identical output on every supported interpreter, and section 11 already says how a file that cannot be parsed is judged.

## Consequences

- The design and test strategy of the Markdown checker are built on this decision.
- Because the flavour is a dry run, Jon may later decide to remove it. The amendment would then be reverted by a further version of the PRD, not by editing this one.
