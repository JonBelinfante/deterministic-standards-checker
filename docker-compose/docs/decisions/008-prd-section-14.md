# 008. The Compose standard follows PRD section 14

Status: **agreed by Jon, 15 November 2026.** The PRD is not changed.

## Decision

- PRD section 14 bans anchors, aliases, merge keys and multi-document files, and says the checker never resolves references. STRUCT-007 enforces this. The parser recognises these only to report them; it never expands them. The large example in the standard is written out in full.
- PRD section 14 says the house structure is a canonical layout. LAYOUT-001 fixes the order of the top-level sections (`x-` keys, `services`, `networks`, `volumes`, `configs`, `secrets`). LAYOUT-002 fixes the order of the keys inside a service. Other layout (nested keys) is not imposed in version 1.
- This corrects the earlier design, which read and expanded anchors and merge keys (wrongly recorded as agreed).

## Consequences

- 41 rules in 9 families. The standard's examples were reordered and checked: no anchors, order as the rules require, and accepted by `docker compose config` as a one-off check.
- The YAML parser is simpler: no expansion.
