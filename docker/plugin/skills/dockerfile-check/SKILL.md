---
name: dockerfile-check
description: Run the deterministic Dockerfile checker on one or more Dockerfiles and fix every finding step by step until the file conforms. Use after writing or editing a Dockerfile, when asked to check, lint or validate a Dockerfile against the house standard, or when a hook reports findings.
---

# Checking a Dockerfile

The checker is a single file, `bin/dockerfilecheck.pyz`, run through a wrapper that first verifies the file's SHA-256. It never builds an image, never runs `docker` and never judges whether the application works. The same files always give the same output.

## Run it

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/bin/check.py" --plan Dockerfile [other.Dockerfile ...]
```

- Run from the directory that holds the files, or pass `--root DIR`. Every file must be inside the root.
- You choose the files. For a project, pass each Dockerfile; each is judged on its own. The checker never guesses which files are Dockerfiles, and never reads a file a Dockerfile names.
- Drop `--plan` to get the full JSON verdict: file, target, line, column, rule, principle, what was found, why, how to fix.
- Exit code 0: every file conforms. 1: at least one does not. 2: usage or input error (a missing file, or one outside the root). 3: there is no verdict, because the checker did not run, the checker file is damaged, or the run did not finish within 600 seconds. Stop and report that.
- A finding names the instruction, variable or flag, never a value. Do not paste secret values into the chat to explain a finding.

## Fix in this order

`--plan` groups the findings by stage, then by rule. Work down the list:

1. **Stage 1, Input.** The file must parse (STRUCT-001), be UTF-8 with LF endings, no byte-order mark and a final newline (STRUCT-002), and start with `FROM` or `ARG` (STRUCT-003). Until it parses, later findings are missing.
2. **Stage 2, Format.** Upper-case keywords (STRUCT-004), the syntax directive on line 1 when BuildKit syntax is used (STRUCT-005), a Windows image is unsupported by this version (STRUCT-007), label keys (LABEL-001) and `ENV KEY=value` (ENV-001).
3. **Stage 3, Structure.** `ONBUILD` (STRUCT-006), base images (BASE), stages (STAGE), the final user (USER), `CMD` and `ENTRYPOINT` (CMD), `COPY` and `ADD` (COPY), layer order (LAYER), global `ARG`s used in a stage (ENV-002) and the working directory (MISC-001, MISC-002).
4. **Stage 4, Constructs.** Packages (PKG), shell in `RUN` (RUN), secrets (SEC), the health check (HLTH), file modes (MODE) and ports (MISC-003).

Fix one group, run the check again, and only then move on. A fix can clear or create findings further down, so do not batch edits across stages. Each finding states the fix; follow it rather than inventing another.

## Common fixes

| Finding | Fix |
| --- | --- |
| SEC-001 on `ENV DB_PASSWORD=...` or `ARG NPM_TOKEN` | Build time: `RUN --mount=type=secret,id=npmrc,target=/root/.npmrc npm ci`, and add `# syntax=docker/dockerfile:1` on line 1. Run time: `ENV DB_PASSWORD_FILE=/run/secrets/db-password` and have the program read the file. Ask first: it changes how the secret is supplied. |
| SEC-002, SEC-005 | Remove the user and password from the URL or command line; pass the path of a secret file, or use a build secret mount. |
| SEC-003 | Do not `COPY` the secrets file; mount it as a build secret. Add it to `.dockerignore`. |
| BASE-001, BASE-002, BASE-003 | Name a version of at least major.minor (`python:3.12.4-slim-bookworm`) or a digest. |
| USER-001, USER-002 | Create a user (`useradd --system --uid 10001 --no-create-home app`) and end the final stage with `USER 10001`. |
| CMD-001, CMD-002 | Write `CMD ["program", "arg"]`; do not wrap it in `sh -c`. If you need shell logic, move it to a script and run that. |
| PKG-001 to PKG-003 | `apt-get update && apt-get install -y --no-install-recommends ... && rm -rf /var/lib/apt/lists/*` in one `RUN`. |
| RUN-001 to RUN-003, RUN-005 to RUN-007 | The `RUN` is not simple shell. Move it to a script, check the script with the Bash checker, `COPY --chmod=0755` it in and `RUN /opt/x/script.sh`. Use `WORKDIR`, not `cd`. |
| RUN-004, RUN-008 | Download to a file, check it (`echo "<digest>  file" \| sha256sum --check --strict`), then run it. Never pipe into a shell. |
| RUN-009 | Add `SHELL ["/bin/bash", "-o", "pipefail", "-c"]` before the first `RUN` that has a pipe. |
| STRUCT-005 | Add `# syntax=docker/dockerfile:1` as line 1. |
| ENV-002 | Add `ARG NAME` inside the stage that uses the global `ARG`. |
| LAYER-001 | Copy the manifest, install, then copy the sources. |

## Rules for fixing

- Change the file. There are no waivers, so never add a comment or a `# check=skip=` directive to silence a rule: it is read and never honoured.
- Do not edit the checker, its data or the checksum file.
- Keep what the image does. If a fix would change that (a secret now supplied as a file, a user now non-root), say so and ask before changing it.
- To read a rule, look in `skills/dockerfile-standard/references/standard.md`, or run the wrapper on a file that breaks it and read the reason and fix.
- A script you move shell into is a separate file: check it with the Bash checker if it is installed. This checker never runs it.
- If the same finding is still there after two attempts, stop and report the rule, the line and what you tried.

## Finish

Stop when the exit code is 0. Say "conforms to the Dockerfile standard, version 1" using the version in the output header. That is a statement about the standard only, not about whether the image works.
