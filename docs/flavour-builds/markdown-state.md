# markdown: state

Where the build is now. Overwritten as it moves; the history is in markdown-journal.md. This is a **dry run on a throwaway flavour**, to prove the methodology.

**Phase:** 1 to 3, parser, facts and core.
**Next action:** the plan's core and parser tasks, from its Status table. Run T0-2 (`.gitattributes`) before the first byte-exact sample is committed. Worktree tasks are brought back with `.agent/takeback.py`.
**Waiting on Jon:** nothing.

## Jon's decisions so far

- 17 December 2026: a throwaway Markdown flavour, small but end to end: about 15 rules in 3 or 4 families, over a narrow dialect of Markdown. Folder `markdown/`, package `markdowncheck`, prefix `MKD-`, suffix `.md`, Python 3.12, local branch `build/markdown`, never pushed.

## Readings

- MKD-BODY-004, open, before the BODY clause author: is a URL that only appears after escapes or entities are resolved (`http\://...`) a bare URL? Recommended: no, search the text as written.
- Autolink definition, open, low stakes: `<me@example.com>` is read as an autolink, as CommonMark does (as built). Recommended: keep.
- MKD-FILE-003, open, before the FILE clause author: a tab only partly used as a fenced block's indentation. The two parser tasks disagree: P-3 recommended content (not reported), P-4 recommends reporting it, because a split tab is exactly the tab the rule's Why is about. Orchestrator recommends P-4's. Also covers a tab split by a block quote marker. The parser records `Line.split_tab`, so either works.
- MKD-DIALECT-002 (C3), open, before the DIALECT clause author: column of an indented code block whose first line has six spaces. Recommended: 7, the first character that is not a space or tab (as built).
- MKD-HEAD-004, open, before the HEAD clause author: heading text of a multi-line setext heading keeps trailing spaces on inner lines. Recommended: keep as written (A5, as built).
- HTML block condition 7, `</pre>` alone on a line: not for Jon yet. To settle against cmark and the full spec at V-1.
- MKD-FILE-002, open, to put to Jon before the FILE clause author: in a file that is not UTF-8, what is the column of its first CR? Recommended: count each byte as one column (as `decode.py` does now).
- MKD-DIALECT-005, open, to put to Jon before the DIALECT clause author: is a tab around a cell of a delimiter row padding? Recommended: no, only a space, as the text is written (FILE-003 fails the file either way).

## Families in flight
None yet. For each: rules, implementer's worktree, freeze manifest and its SHA-256, failed verifications.

## Methodology findings

Fixes to tools, agents or the runbook are committed on their own, so they can be cherry-picked onto the feature branch.

| Agent run | Tokens | Rework rounds | Result |
|---|---|---|---|
| Setup check | 22,374 | 0 | Hooks run; a worktree starts from HEAD |
| 1 Researcher | 147,380 | 2, both for the hook | 28 sources registered and checked; 5 repositories proposed |
| 2 Standard drafter, draft | 231,160 | 0 | 17 draft rules in 4 families; 13 minutes |
| 3 Proxy tester | 203,304 | 0 | 9 rules tried: 8 keep, 1 not tested; 11 minutes |
| 2 Standard drafter, revise | 93,681 plus a format fix | 1, a malformed report | 17 rules unchanged, 3 fix texts extended |
| 2 Standard drafter, write-up | 92,440 | 0 | `rules-approved.json`, 17 rules; 5 minutes |
| 4 Architect | 350,293 | 0 | Design, test strategy, corpus plan, 40-task plan, 12 decisions; 23 minutes |
| 5 Scaffolder, T0-1 | 117,252 | 0 | Skeleton; 13 tests, gates pass first time; 9 minutes |
| 6 Facts builder, F-1 | see notification | 0 | `standard.py`, one reading for Jon |

Times Jon had to step in, other than the planned stops: 1, to approve the hook fix.

Snags:

1. The hook refused the researcher's `source_register add`, because the check for network use matched the URL and the word `gh`. The hook's unit tests and live smoke test never registered a real URL. Fixed in `42c49ac0` and `21da8ea3` (a URL with `?` must be quoted).
2. The saved "sources" are summaries written by the fetch tool's model, not copies of the pages, so the SHA-256 pins a summary. Not fixed: the researcher needs a way to save a page as it is.
3. The researcher's definition asks for 5 to 10 repositories, whatever the size of the flavour. Harmless here.
4. The runbook's download script takes every file with the suffix and ignores the `paths` the researcher proposed, so changelogs, issue templates and the like are in both sets. Not fixed.
5. The proxy tester writes its throwaway scripts into `FOLDER/docs/design/proxy/`, where a checkpoint would commit them, and tracked Python must pass the house checker (they do not). The orchestrator moved them to the git-ignored `.agent/proxy/markdown/`, so the report's path to them is stale. Not fixed: the agent should write its scripts under `.agent/`.
6. Samples that are not UTF-8 cannot be written by agents with no shell. The architect's answer is `make py-bytes` (Markdown decision 011), which needs a new step in the runbook. Fixed in the runbook, 17 December.
7. `rule_skeleton` knows only Python's base classes: no `NodeRule`, and its `TreeRule` stub imports `ast`. Found by C-5. Not fixed: needed before the first rule family.
