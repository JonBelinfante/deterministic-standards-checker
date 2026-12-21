# 005. Mechanical definitions for the rules that could not be judged

Status: **agreed by Jon, 15 November 2026** (decision 010 applies to rule text; the rules are not released yet). Recorded 15 November 2026.

## Decision

A rule is pass or fail on a definition the checker can apply. Where the text left a judgement to the reader, the text now states the test.

| Rule | Was | Now |
| --- | --- | --- |
| NAMING-001 | Already a list of placeholder words and single characters; the rationale mentioned "judgement". | Rationale only: the rule catches the plainly empty names; judging the rest is left to review. The test is unchanged. |
| NAMING-002 | "should use reverse-DNS" (not a test). | A label key of a service, network or volume has at least three dot-separated parts, each a Domain Name System (DNS) label name (no underscore). `com.example.app.tier` passes; `tier` and `app.tier` fail. |
| NAMING-003 | "custom labels" (scope unclear; overlapped NETWORK-003 and VOLUME-003). | A service's label key must not begin with `com.docker.compose.`. Networks and volumes keep NETWORK-003 and VOLUME-003, so each finding has one rule. |
| SECRET-005 | Case not stated. | The word match ignores letter case: `db_password` and `DB_PASSWORD` both count. |
| VOLUME-005 | "path-based" (not a test). | A source that starts with `/`, `~` or `.` is a bind mount, in short or long syntax, and must start with `./` or `../`. |

## Why

P1 (fail predictably): a rule that cannot be applied the same way on every run is not a rule. Each row above removes a point where two checkers, or two readers, could disagree.

## Consequences

- Golden samples are needed for each changed rule, one pass and one fail (acceptance criterion AC6).
- The overlap between NAMING-003 and NETWORK-003 / VOLUME-003 is removed by scope, not by renumbering, so the gap-free IDs in each family stay.
- Changes are listed in the standard's version history. A `docker-compose/CHANGELOG.md` starts with the first release (decision 010 and AC18).
