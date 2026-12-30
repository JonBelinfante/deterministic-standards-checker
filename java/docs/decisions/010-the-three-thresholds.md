# Java decision 010. The three tunable numbers

Status: **the three numbers, their defaults and their names were taken by Jon (standard decisions A5, D7 and E7, 22 December 2026). The form of the configuration file is proposed with the design, for Jon. Approved by Jon with the design on 22 December 2026.**

## Decision

1. Three numbers can be tuned: `max_file_lines` (STRUCT-010, default 500), `max_class_methods` (CLS-001, 15) and `max_class_fields` (CLS-002, 10). Every other number is fixed in the checker. Nothing else is configurable (PRD section 12, AC8).
2. The Bash form carries over (Bash `config.py`): `check --config FILE`, a file of lines `name = integer`, with blank lines and `#` comments. An unknown name (a rule identifier included), a name given twice, a value that is not a whole number of at least 1 (Jon, Q83, 23 December 2026) and any other line are exit 2 and name the line. Without `--config`, the defaults hold. Only `sources.py` reads the file.
3. The values in force are stated in the header of every verdict, defaults included, in the fixed order `max_class_fields`, `max_class_methods`, `max_file_lines`, so a verdict names the law it applied (PRD section 12). They are never a function of the environment.
4. Rules receive the values when the registry builds them (`all_rules(limits)`), not from a global. Only the three rules read them.

## Why

Jon decided that these three numbers are tunable. The smallest form that does it is the Bash one, which is already approved for a released checker. The test that the flavours without thresholds have, "no option names a rule or a limit", is rewritten for Java as "the only name the configuration accepts is one of these three, and no option names a rule".
