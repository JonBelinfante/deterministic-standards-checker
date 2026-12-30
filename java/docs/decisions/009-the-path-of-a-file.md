# Java decision 009. The path that STRUCT-008 and STRUCT-009 read

Status: **proposed with the design, 22 December 2026, for Jon. Approved by Jon with the design on 22 December 2026.**

## Decision

1. The only thing a rule knows about where a file is, is `source.path`: the path of the resolved file relative to the resolved `--root`, with `/` separators and no leading `/`. It is the path that appears in the output, so a rule and the report agree. `sources.py` makes it, as Python's `sources.resolve` does; no rule reads the file system.
2. STRUCT-008 compares the part after the last `/` with `Name.java`, byte for byte, and letter case matters. STRUCT-009 compares the directories of the path, from the right, with the parts of the declared package. The directories above them are not looked at, so any source root passes (standard decision B10): `src/main/java/com/example/Order.java` and `com/example/Order.java` both match `com.example`.
3. A file outside the root, or a link that resolves outside it, is exit 2, as for every flavour.
4. A file named in two ways (a link and its target, or the same file with different letter case on a case-insensitive file system) is two inputs if the resolved paths differ, and the output depends on the name the caller gave. This is a known gap, stated in the test strategy.
5. `package-info.java` (by its name) is exempt from STRUCT-007 and STRUCT-008, and `module-info.java` is not special: its `module` declaration does not parse.
6. In a golden sample the path is the sample's own name, unless `paths.json` in the rule's folder gives the path to judge it under (decision 011). In the corpus, the root is `corpus/`, and each file sits in the folders of its package.

## Why

The path in the verdict is already relative to a declared root (PRD section 10), so rules that read it stay deterministic: the same files under the same root give the same bytes, and the working directory plays no part (AC2). Resolving the link gives one path for one file, the Python precedent.
