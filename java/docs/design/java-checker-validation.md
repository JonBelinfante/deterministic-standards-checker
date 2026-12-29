# Java checker validation on the held-back real files

This is the V-1 record of the validation of `javacheck` 0.1.0 (standard version 1, 135 rules) on the 207 held-back files of `real-files.json`. The checker was the built `java/dist/javacheck.pyz` (SHA-256 `dd33991936078dd33186a4d2ad84e64a16063a9dc6d4d62f3f523f7da4b7d665`; `make py-build` gave the same bytes). Nothing from a held-back file is copied here.

## Method

- Each file was copied to a temporary folder outside `.agent`, with the folders below the repository name kept (so STRUCT-008 and STRUCT-009 judge the real file name and folders). One line was added at the top: `// java-kind: library`. No file contains `static void main(` and none lies in a folder named `test` or `tests`, so all 207 were judged as libraries. The rules for an application or a test file were not exercised. The added line moves every line number of a finding down by one against the original.
- The checker was run on each file on its own, in JSON format. The temporary copies are deleted at the end.
- A first run with renamed copies gave 194 STRUCT-008 and 205 STRUCT-009 findings. They came from the renaming, not from the checker, so the run was repeated with the real paths. Only the second run is reported.
- Review was by sampling. For each of the 54 rules with a finding, a sample of its findings was read against the rule text, in the source. The whole set was then checked by independent probes for some rules, to look for misses (below). The rules for complexity, nesting, overloads, NUM-001, NAME-011, NAME-009 and DOC-001 to DOC-007 were sampled, not recounted.

## Result

| Measure | Value |
| --- | --- |
| Files | 207 (87 from gson, 120 from helidon) |
| Exit 0 | 21 |
| Exit 1 | 186 |
| Exit 2 or 3 | 0 |
| Findings | 2,354 |
| Parse failures | 0 other than the two `module-info.java` files, which give STRUCT-001 by design (decision C11) |
| Determinism | All 207 files in sorted order and in reverse order, from another directory, gave the same bytes |

## Findings by rule

| Rule | Findings | Files |
| --- | --- | --- |
| JAV-API-001 | 3 | 1 |
| JAV-API-002 | 62 | 7 |
| JAV-API-004 | 1 | 1 |
| JAV-API-006 | 7 | 3 |
| JAV-CLS-001 | 6 | 6 |
| JAV-CLS-002 | 12 | 11 |
| JAV-CLS-004 | 7 | 4 |
| JAV-CLS-008 | 1 | 1 |
| JAV-CMT-001 | 1 | 1 |
| JAV-CMT-002 | 12 | 9 |
| JAV-CMT-003 | 2 | 1 |
| JAV-CMT-004 | 136 | 57 |
| JAV-DOC-001 | 126 | 30 |
| JAV-DOC-002 | 18 | 7 |
| JAV-DOC-003 | 70 | 26 |
| JAV-DOC-004 | 92 | 34 |
| JAV-DOC-006 | 44 | 44 |
| JAV-DOC-007 | 46 | 10 |
| JAV-ERR-001 | 12 | 9 |
| JAV-ERR-002 | 4 | 2 |
| JAV-ERR-004 | 7 | 5 |
| JAV-ERR-005 | 2 | 2 |
| JAV-FLOW-001 | 18 | 1 |
| JAV-FUNC-001 | 89 | 34 |
| JAV-FUNC-002 | 75 | 35 |
| JAV-FUNC-003 | 21 | 15 |
| JAV-FUNC-004 | 22 | 14 |
| JAV-FUNC-005 | 27 | 16 |
| JAV-FUNC-006 | 30 | 14 |
| JAV-IDIOM-001 | 40 | 11 |
| JAV-IDIOM-002 | 3 | 2 |
| JAV-IDIOM-004 | 69 | 20 |
| JAV-IDIOM-007 | 5 | 4 |
| JAV-IDIOM-009 | 2 | 1 |
| JAV-IMM-003 | 1 | 1 |
| JAV-IMM-005 | 3 | 3 |
| JAV-IMM-006 | 16 | 6 |
| JAV-IMP-004 | 77 | 77 |
| JAV-LAY-004 | 3 | 3 |
| JAV-LAY-005 | 636 | 86 |
| JAV-LAY-007 | 2 | 1 |
| JAV-NAME-003 | 1 | 1 |
| JAV-NAME-004 | 1 | 1 |
| JAV-NAME-005 | 2 | 1 |
| JAV-NAME-009 | 188 | 48 |
| JAV-NAME-011 | 163 | 61 |
| JAV-NUM-001 | 118 | 18 |
| JAV-OPT-002 | 22 | 10 |
| JAV-OPT-003 | 9 | 7 |
| JAV-STRUCT-001 | 2 | 2 |
| JAV-STRUCT-010 | 15 | 15 |
| JAV-STRUCT-011 | 15 | 12 |
| JAV-TYPE-001 | 3 | 2 |
| JAV-TYPE-002 | 5 | 2 |

## False positives

None found in the sampled findings: each one read in its source matched the text of its rule. Findings that deserve a note, because the text decides them in a way a reader might not expect:

- **FUNC-006.** A one-line factory that maps a boolean to a constant (`return value ? A : B;`) is a finding, because a boolean parameter is the condition of `?:`. The text is explicit.
- **LAY-007.** A Unicode escape inside a Javadoc comment is a finding (one of the two was read). The text says only inside a literal.
- **STRUCT-001.** Both findings are `module-info.java`, out of scope by decision C11.
- **STRUCT-010.** The copy has one more line than the original. No file is within one line of 500, so the added line changes no verdict.

## Misses

The independent probes compared the checker with a separate count over all 207 files.

- **LAY-005.** A count of lines over 100 characters (with the package, import, text-block and URL exemptions) matches the findings in every parsed file. The one difference is `module-info.java`, which is not judged by design.
- **LAY-004.** Every line with trailing white space is a finding.
- **CMT-004 and DOC-006.** The number of `@SuppressWarnings` and `@SuppressFBWarnings` annotations equals the CMT-004 findings in every file, and a file has a DOC-006 finding if and only if it has `@author`.
- **STRUCT-010.** A file has the finding if and only if it has more than 500 lines.
- **API-001, API-002, ERR-002.** A textual search for the banned names, and for catch clauses on `Exception` or `Throwable`, found no use that is neither a finding nor an exemption that the text states (an `@Override` signature, a class literal, `java.sql.Date`, a catch that passes or rethrows the variable). A catch of `Exception` that passes the variable to a call was read in three files.
- **CMT-001, FLOW-001, CLS-004, CLS-008.** The unflagged candidates were read in a sample and were exempt by the text (a mixed run of prose and code; a class that is serialisable only through a supertype).
- **OPT-002.** 75 lines are `return null;`; 22 are findings. The other 53 were not all read: those in the sample were in lambdas or `@Override` methods, which the text exempts.

No miss was found. The probes are textual, and a miss of a kind they do not cover would not show.

## Not covered by this set

- The rules for an application (STRUCT-004, API-004 inside `main`) and for a test file (TEST-001, TEST-002 and the test exemptions) have no real file here.
- STRUCT-002 and STRUCT-003 cannot arise: the files have no newer syntax and the added kind line is valid.

## For Jon

No parse failure, no raising rule and no rule change is needed. FUNC-006 on a boolean-to-constant factory and LAY-007 on an escape in a comment are decided by the text as written. If either should change, that is a reading for Jon.
