---
name: compose-standard
description: Write a Docker Compose file that conforms to the house Compose standard (43 rules, checked by a deterministic checker). Use whenever you create, edit or review a docker-compose.yaml, compose.yaml or override file, before writing it, and when asked what the Compose standard requires.
---

# Writing a Compose file to the standard

The standard is in `references/standard.md`. Read the section you need, not all of it. The examples in `references/examples/` conform: the small, medium and large files, and the two components. Copy their shape.

## Before you write

1. Put `# compose-kind: complete` on line 1 if the file runs by itself, or `# compose-kind: component` if it is combined with another file (an override, say). The checker never guesses the kind.
2. Settings that differ between machines or environments (ports, hosts, names, versions) are `${VAR}` references. Their values live in `.env`, which is not committed. Passwords and keys are not in the file or in `.env`: they are Docker secrets read from files under `/run/secrets/`.
3. Write each service out in full. No anchors (`&`), aliases (`*`), merge keys (`<<`) or second documents: nothing is resolved by reference.
4. Keys in a service follow the standard's order (LAYOUT-002); the top-level sections follow theirs (LAYOUT-001).

## Secrets: the one pattern (SECRET-005, SECRET-007, SECRET-008)

A password, key or token is a file, never text in the Compose file, `.env` or the environment:

```yaml
services:
  db:
    image: postgres:16
    secrets:
      - db-password                                      # mount it in THIS service (SECRET-008)
    environment:
      POSTGRES_PASSWORD_FILE: /run/secrets/db-password   # the variable holds a path (SECRET-005)
secrets:
  db-password:
    file: ./secrets/db-password.txt                      # relative path, git-ignored (SECRET-004)
```

- The variable must be a `*_FILE` name (or any sensitive name) whose value starts with `/run/secrets/`. The image must read the file: official images do (`POSTGRES_PASSWORD_FILE`, `MYSQL_ROOT_PASSWORD_FILE`); for your own code, read the path in the variable.
- `${DB_PASSWORD}`, `${DB_PASSWORD:?msg}`, a literal and a bare name are all reported. So is a secret in `build.args`, in a `--password=x` or `NAME=x` word of `command`, `entrypoint` or `healthcheck.test`, or in a label key. Pass the path instead (`--password-file=/run/secrets/db-password`).
- A short name `db-password` is mounted at `/run/secrets/db-password`; with `target: pw` it is `/run/secrets/pw`.
- User names are not secrets: `POSTGRES_USER: ${DB_USER}` from `.env` (SECRET-006).
- Add `secrets/*` to `.gitignore`.

## The rules by family

- Structure: `services:` present and not empty in a complete file; no `include:` or `extends:`; the file matches the Compose Specification schema.
- Services: `image` or `build` (complete files); a valid name; `container_name` only with one replica; relative build contexts; one Dockerfile source; `depends_on` in the long form with `service_started`, `service_healthy` or `service_completed_successfully`, and a `healthcheck` on any service waited on as healthy.
- Networks, volumes, secrets, configs: every name a service uses is defined at the top level (or is external); names are lowercase DNS labels; a secret or config has one source; paths are relative; bind mounts start with `./` or `../`.
- Naming: no single-character or placeholder names (`test`, `tmp`, `foo`); labels are reverse-DNS (three or more parts); no `com.docker.compose.` prefix in service labels.
- Environment: `${VAR}` interpolation only, with no unknown operators; hosts, names, URLs and versions are references; `environment:` is a mapping; ports are references whose values in the env file are whole numbers from 1 to 65535; a sensitive variable (PASSWORD, SECRET, TOKEN, KEY, ...) has a path under `/run/secrets/` as its value (`POSTGRES_PASSWORD_FILE: /run/secrets/pg-password`) and that secret is listed under the same service's `secrets:`; never a literal, `${VAR}` or no value; no secret in a build argument, a `NAME=value` command word or a label; a user variable is `${VAR}` with no literal or default.

Do not invent other rules. If you are unsure of one, read its text in `references/standard.md` under its family.
