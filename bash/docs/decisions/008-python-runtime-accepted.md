# 008. A Python runtime on the target machine is accepted

Status: accepted by Jon Belinfante, 10 November 2026. A standards and requirements decision.

## Context

AC15 in the Product Requirements Document (PRD) says that the binary runs with no runtime or package installation on a clean target machine. Constraint 7 asks for a single self-contained binary. A Python implementation of the Bash checker (`bashcheck/`) conflicts with both.

## Decision

Python on the target machine is acceptable. The PRD will be amended to match.

## Consequences

- PRD v1.3 (terms in section 8, sections 4.1, 4.3, 6, 10, 15, 18, 19, AC1, AC15, AC17) approved by Jon Belinfante on 2026-11-10. The Constitution needs no change. P6 asks that a checker declare what it needs from outside. The checker declares its interpreter requirement.
- CLAUDE.md constraint 7 now matches.
- Determinism (PRD section 10) still holds. The checker uses the standard library only, and its output is identical on every supported interpreter version (Python 3.9 or later). The verdict therefore omits the interpreter version.
- `PYTHONHASHSEED`, locale and time zone must not change output; the outline already passes this test.
