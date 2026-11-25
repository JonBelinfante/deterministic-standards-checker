# 014. Secrets management: secret files, and nowhere else

Status: **agreed by Jon, 20 November 2026.** Made before the first release, so it is part of standard version 1 and checker 0.1.0. Amends the behaviour of SECRET-005 (decision 011 is unchanged).

## Decision

1. **SECRET-005.** A sensitive variable in `environment:` has a path under `/run/secrets/` as its value. The rule reports a literal, any `${VAR}` reference and no value.
2. **SECRET-007 (new).** A secret is not passed by `build.args`, by a `NAME=value` or `--name=value` word of `command`, `entrypoint` or `healthcheck.test`, or by a label key. Names ending FILE, PATH or DIR are locations and are not judged. A value under `/run/secrets/` is not judged either. A value in a separate word is not judged.
3. **SECRET-008 (new, complete files only).** A `/run/secrets/NAME` environment value is mounted by the same service's `secrets:` (short name, long `source`, or `target`).
4. A rule that reads a section reports any alias or merge key in it.

## Why

A value in `.env` or the host environment is inherited by every process in the container and shown by `docker inspect`. A file mounted under `/run/secrets/` is read-only and visible to that container only. A build argument is kept in the image history; a command line is shown by `ps`. Found by moving a real replication stack to secrets: the version 1 rule accepted the password in `.env`.

## Consequences

- Files that inject `POSTGRES_PASSWORD: ${PG_PASSWORD}` now fail; they move to `POSTGRES_PASSWORD_FILE` and a top-level secret.
- The checker matches names by whole part, so it does not recognise `PGPASSWORD`. Substring matching would flag `MONKEY`; the choice is left to review.
- Standard version 1, checker 0.1.0 (nothing was released before it).
