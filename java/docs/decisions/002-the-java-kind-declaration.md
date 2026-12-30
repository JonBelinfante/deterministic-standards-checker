# Java decision 002. The kind declaration

Status: **the comment and the three words were taken by Jon (standard decision A2, Repository decision 010, item 5). The exact form and the name of the field in the verdict are proposed with the design, 22 December 2026, for Jon. Approved by Jon with the design on 22 December 2026.**

## Decision

1. The first line of the file is exactly `// java-kind: application`, `// java-kind: library` or `// java-kind: test`. A byte order mark before it is removed first (and reported by LAY-001), and the line ends at the first CR or LF, so a CR LF line end does not make the declaration invalid (LAY-002 reports it). Nothing may follow the kind word on the line: a trailing space, a second word or a different spelling is no declaration, and STRUCT-003 fails. Letter case matters.
2. `javacheck/syntax/kind.py` reads the declaration from the decoded text, before the lexer runs, so a file that does not parse still has its kind (it matters only to the rule that judges it, STRUCT-001, which is for every kind).
3. A file with no valid declaration has no kind. It is judged only by the rules whose profiles are `A, L, T` (STRUCT-003 itself among them), as the standard says.
4. The JSON verdict gives each file a `kind` (`application`, `library`, `test` or `null`), where Python gives `profile`. The text form prints the kind after the path.
5. The checker never infers a kind from a file's name, its `main` method or its imports (PRD F7, AC23).

## Why

It is the Python decision carried over (Python decision 003) with the Java comment marker, and the PRD says a file declares its kind. Exact matching is the simplest bright line: a rule that accepted a trailing space would need a second reading of what "valid" means. The field is called `kind` because the standard and the PRD call it a kind, not a profile.

## Cost

A file with a trailing space after its kind word gets two findings (STRUCT-003 and LAY-004), and the kind rules are not judged on it.
