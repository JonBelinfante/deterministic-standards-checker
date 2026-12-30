# Java decision 025. The standard rises from version 1 to version 2

Status: **Approved by Jon on 30 December 2026**, with the amendments for standard version 2 (`java/docs/design/java-0.2.0-amendments.md`, decisions 14, 15 and 16).

## Decision

The Java standard is version 2. It has the same 135 rules in 21 families as version 1, and no principle link changes, so the counts of the principles do not move. Twelve rules change their text, reason or fix, and API-002 changes its profiles: STRUCT-001, ERR-002, ERR-004, IMP-005, API-002, API-006, API-007, TEST-002, FUNC-003, IDIOM-008, IMM-006 and NAME-011 (Java decisions 020 to 024). `docs/rules-approved.json` takes `"version": 2`, and the checker's own `rules.json` must equal it, so the build imports the file. The checker is 0.2.0.

The reasons of NAME-011, API-007, ERR-004 and IMM-006 were shortened to 63 words or fewer, as Jon asked on 30 December 2026: the detail of each exemption is in the rule's text, and the reason says in plain words what the rule is for. The reasons of IMM-006, API-007 and TEST-002 keep the current approved reason and add one new sentence (Jon accepted this).

Every change only loosens. A file that conforms to version 1 conforms to version 2, because each change removes findings and none adds one. Two cases are worth naming: API-002 no longer judges a test file, and STRUCT-001 passes a `module-info.java` that version 1 failed.

## Why

Version 1 was released with checker 0.1.0, and the verdict reads "conforms to the Java standard, version Y". The same number must not give two verdicts for one file, so a change of the text of a rule after a release is a new version. The other flavours follow this: Bash 9, Markdown 9 and Python 2.

## What is still to do

- Re-run the 493 real files on the approved wording, as Jon approved. The recommendation was to do this before the amendments are built, and it has not been done. It is the only way to show that the narrower forms clear the findings the wider requests cleared.
- List the frozen samples whose results change, then ask Jon: a change to any golden result needs a changelog entry, and a re-freeze needs his approval. No sample is touched by this decision.
- The standard's prose (status, applicability, definitions, known gaps, the untested list, the version history) is edited by the build from `java/docs/design/java-0.2.0-standard-edits.md`, because `java/docs/java-standard.md` is generated from the rule data.
- Sources to add to the register, which the researcher does: JLS 7.7 (the module directives), the Java SE 21 page of `com.sun.net.httpserver`, the pages of `Class.getRecordComponents` and `RecordComponent`, JLS 8.10.4 (the access of a record's canonical constructor), `Function.andThen`, and `Date.toInstant`, `toZonedDateTime` and `GregorianCalendar.from` (the register names only some of these).
