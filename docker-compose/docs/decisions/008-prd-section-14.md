# 008. The Compose standard follows PRD section 14

Status: **agreed by Jon, 15 November 2026.** The Product Requirements Document (PRD) is not changed.

## Decision

- PRD section 14 bans anchors, aliases, merge keys and multi-document files, and says the checker never resolves references. STRUCT-007 enforces this. The parser recognises these only to report them; it never expands them. The standard writes out the large example in full.
- PRD section 14 says the house structure is a canonical layout. LAYOUT-001 fixes the order of the top-level sections (`x-` keys, `services`, `networks`, `volumes`, `configs`, `secrets`). LAYOUT-002 fixes the order of the keys inside a service. Version 1 does not impose other layout (nested keys).
- This corrects the earlier design, which read and expanded anchors and merge keys (wrongly recorded with the status agreed).

## Consequences

- 41 rules in 9 families. The standard's examples were reordered and checked. They have no anchors and follow the order the rules require. `docker compose config` accepts them as a one-off check.
- The YAML Ain't Markup Language (YAML) parser is simpler: no expansion.
