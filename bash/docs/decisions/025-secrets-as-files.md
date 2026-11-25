# Bash decision 025: secrets are files, and a location is not a secret

Status: **agreed by Jon, 20 November 2026** (Bash decision 010 approval of the rule texts). Standard version 8, checker 0.8.0.

## Decision

1. A name ending in `_file`, `_path` or `_dir` (any case) is a location, not a secret. `secret_like` (`bashcheck/tables.py`) returns false for it, so CFG-001, OBS-007 and SEC-005 all stop reporting it.
2. New BSH-SEC-008: a command that redirects standard output to a file (`>`, `>>`, `>|`) does not expand a secret-like variable unless an earlier `umask` has `7` in the group and other digits.

## Why

The Compose standard (Compose decision 014) now moves secrets to files read through `*_FILE` variables. OBS-007 and SEC-005 reported a Bash script that follows the same convention (`REPLICATION_PASSWORD_FILE`), because the name contains `password`. A secret written to a file with the default umask is readable by other users until someone restricts it.

## Limits

SEC-008 does not follow copies, here-document bodies or `tee`. It judges the position of `umask` by line, not by control flow.
