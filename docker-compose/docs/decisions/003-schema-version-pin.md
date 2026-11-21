# 003. One schema version, pinned in the checker and named in the verdict

Status: **agreed by Jon, 15 November 2026.** Replaces the earlier decision on a Docker Compose plugin version, which no longer applies.

## Decision

- The checker carries exactly one schema (decision 002). There is no range and no option to choose another.
- The verdict header records the schema's source commit and SHA-256 next to the checker version.
- Updating the schema is a checker release: refresh the file, re-run the golden tests, read the diff of results, and list any changed golden result in the changelog (AC18).

## Why

Same checker version, same input, same output (AC1). With the schema inside the checker, nothing outside it can change a verdict.
