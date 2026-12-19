# 002. STRUCT-002 validates against a Compose schema built into the checker

<!-- toc -->

- [Decision](#decision)
- [Why](#why)
- [Pinned schema](#pinned-schema)
- [Consequences](#consequences)

<!-- tocstop -->

Status: **agreed by Jon, 15 November 2026.** Replaces the earlier proposal to depend on the Docker command-line interface (CLI). That proposal would have needed a Product Requirements Document (PRD) amendment (acceptance criteria AC15, AC17). The PRD is not changed.

## Decision

- The checker carries a pinned copy of the Compose Specification's JavaScript Object Notation (JSON) schema (`composecheck/data/compose-spec.json`, draft 2020-12) and validates every file against it with its own standard-library validator. Docker is not used, called or needed.
- STRUCT-002 applies to every file, complete or component. The schema requires no `image` or `services`, so a component can be validated alone.
- The validator supports only the keywords the schema uses: `type`, `properties`, `patternProperties`, `additionalProperties`, `unevaluatedProperties`, `items`, `uniqueItems`, `$ref` (local), `$defs`, `oneOf`, `anyOf`, `allOf`, `enum`, `required`, `pattern`, `minimum`, `maximum`. The validator ignores annotations (`title`, `description`, `default`, `deprecated`). A schema keyword outside this list stops the build's own test, so an update cannot silently change what is checked.
- The validator accepts a scalar that is a bare `${VAR...}` reference wherever the schema expects a number, integer or boolean. The checker judges the file as written, not after interpolation.
- Each finding takes the line and column of the offending key or value in the checker's own tree.

## Why

AC15 and AC17 say the target needs only the interpreter. A Docker dependency would break that and needs a PRD change, which Jon declined. A built-in schema keeps one self-contained file, gives the same answer on every machine, and locates every finding.

## Pinned schema

- Source: <https://github.com/compose-spec/compose-spec>, `schema/compose-spec.json`, commit `3a4a6995e4a971f6173dff9130cb3e38e6738651` (23 October 2026).
- Secure Hash Algorithm 256 (SHA-256): `d549057ebc2925f39f62799eab0db7b9e2c18b35b6c00595199116da3ed10e64`.
- Licence: Apache-2.0 (the Compose Specification). The notice is kept with the file when the checker is built.

## Consequences

- The validator and its tests are new code (`schema.py`; golden cases for STRUCT-002).
- The schema changes only by a checker release, with a changelog entry (AC18). The verdict header names the schema commit.
- The checker may differ from a given Docker version on what is valid. The standard's claim is conformance to the pinned schema, not to Docker.
- What the schema cannot express stays with the named rules (undefined references and circular `depends_on`, for example).
