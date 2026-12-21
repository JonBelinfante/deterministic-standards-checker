# Corpus sources

Sample Dockerfiles to define the Dockerfile standard against (phase A of the plan in `CLAUDE.md`). Every file here was **authored for this corpus** to follow the patterns found in production Dockerfiles; none is copied from a third party, so no third-party licence applies. Base images and tags are real and pinned at the time of writing; they are not pulled or built by anything in this repository.

Size classes: **small** (one stage, about a dozen instructions), **medium** (two stages or about thirty instructions), **large** (three stages or more, build arguments, BuildKit features). "Poor" files are deliberately wrong, to give the rules something to catch.

## Application images (use-case group 1)

| File | Case | Size | Good for |
| --- | --- | --- | --- |
| `01-python-web` | Python web service, pip, gunicorn | small | pinned base, `--no-cache-dir`, non-root numeric `USER`, exec-form `HEALTHCHECK` and `CMD` |
| `02-python-multistage` | Python venv built in one stage, copied to a slim runtime | medium | `ARG` before `FROM`, stage names, `COPY --from`, `LABEL`, `ENTRYPOINT` plus `CMD` |
| `03-node-service` | Node.js, production dependencies only | medium | `# syntax=` directive, `RUN --mount=type=cache`, `npm ci`, `COPY --chown`, `USER node` |
| `04-go-static` | Go static binary into distroless | medium | `CGO_ENABLED=0`, non-root distroless base, `USER uid:gid`, no shell in the runtime |
| `05-java-spring` | Java Spring Boot, Maven, layered jar | medium | JRE not JDK at runtime, `&&` chain across lines, `ENV` with a JVM option |
| `06-dotnet-service` | .NET SDK build, ASP.NET runtime | medium | restore then publish layers, `USER app`, `ENV` with several values |
| `07-rust-binary` | Rust binary with a dependency-caching layer | medium | `# syntax=`, `RUN --mount=type=cache`, `echo > file` inside a `RUN` chain, `ca-certificates` |
| `08-ruby-rails` | Rails with asset precompile | large | three stages, `ARG` before `FROM` used in `FROM`, `${BUNDLE_PATH}` in `COPY`, `HEALTHCHECK` shell form with `curl` |
| `09-php-fpm` | PHP-FPM with extensions, Composer copied from its image | medium | `FROM composer`, `docker-php-ext-install`, `$(nproc)` inside `RUN` |
| `10-c-program` | C program built with make | small | compiler stage, plain Debian slim runtime |
| `11-cpp-service` | C++ service, CMake and Ninja | medium | `ARG DEBIAN_FRONTEND` in both stages, a long `apt-get install` list, `cmake --install` |
| `12-scala-sbt` | Scala service, sbt, cached dependency layer | large | `FROM deps AS build` (a stage based on a stage), `LABEL` block, `WORKDIR ${APP_HOME}`, `HEALTHCHECK` through `bash` and `/dev/tcp` |

## Static sites and proxies, workers and jobs, tooling, data and infrastructure

| File | Case | Size | Good for |
| --- | --- | --- | --- |
| `30-spa-nginx` | single-page app built in Node, served by unprivileged nginx | medium | build stage then static runtime, `nginxinc/nginx-unprivileged`, `wget` health check |
| `31-nginx-proxy` | nginx reverse proxy with its own config | small | `COPY` of a config tree, two `EXPOSE` ports, `STOPSIGNAL SIGQUIT` |
| `32-haproxy` | HAProxy load balancer | small | `COPY --chown` to the service user, `STOPSIGNAL SIGUSR1`, `CMD` with flags |
| `33-celery-worker` | background worker, no port | medium | no `EXPOSE`, `STOPSIGNAL SIGTERM`, `ENTRYPOINT` plus `CMD`, a `HEALTHCHECK` that is not HTTP |
| `34-batch-job` | one-shot job | small | no `HEALTHCHECK`, exit code as the result, `ENTRYPOINT` only |
| `35-cli-terraform` | CLI tool with a pinned binary verified by checksum | medium | `ARG` with no default, `curl` then `sha256sum --check`, a five-command `&&` chain with a pipe |
| `36-cli-aws` | CLI tool from a pinned package | small | `pip install pkg==version`, `useradd --create-home` |
| `37-ci-build-image` | toolchain image for pipeline jobs | large | `# syntax=`, `ARG` before `FROM`, a stage chain `base`, `node`, `ci`, `RUN --mount=type=cache`, `LABEL` after `USER` |
| `40-postgres-extension` | official database image plus an extension and init scripts | medium | `*_FILE` secret variables in `ENV`, `COPY --chmod`, `docker-entrypoint-initdb.d` |
| `41-redis-config` | Redis with a baked-in config | small | `COPY --chown`, `HEALTHCHECK` on one line |
| `42-metrics-exporter` | Prometheus exporter with fixed arguments | small | a non-root user that is not created (`nobody`), a long `CMD` list |
| `92-poor-nginx-latest` | POOR: static site image | small | untagged base, `COPY . .`, `chmod -R 777`, no health check, root |
| `93-poor-ci-image` | POOR: CI image | medium | `latest`, a token in `ENV`, `ENV KEY value` legacy form, `ADD` of a URL, one huge `RUN` with a pipe into a shell, a loop and a branch, unpinned installs, shell-form `CMD`, root |

## Platform patterns

| File | Case | Size | Good for |
| --- | --- | --- | --- |
| `50-multiarch-go` | multi-architecture build | medium | `FROM --platform=$BUILDPLATFORM`, `ARG TARGETOS`/`TARGETARCH` with no default, a continued `RUN` with variables in the environment prefix |
| `51-build-secret` | registry credentials as a BuildKit secret | medium | `RUN --mount=type=secret`, two `--mount` flags on one `RUN`, `COPY --link`, a comment above a `RUN` |
| `52-heredoc-copy` | config files written with `COPY` here-documents | medium | `COPY <<EOF` and `COPY <<'EOF'` (quoted delimiter), multi-line content that is not shell and must not be judged as shell |
| `53-test-stage` | a test stage built with `--target test` | medium | `--mount=type=bind`, stages `base`, `test`, `runtime`, comments that carry commands |
| `54-onbuild-base` | moved to `failures/F-STRUCT-06-onbuild-base` in phase B (ONBUILD is banned) | | |
| `55-windows-escape` | moved to `failures/F-STRUCT-07-windows-base-image` in phase B (Windows is out of scope for version 1) | | |
| `56-shell-pipefail` | `SHELL` set to bash with `pipefail` | small | `SHELL` instruction, a pipe in `RUN` that is safe because of `pipefail` |
| `57-comments-in-continuation` | comments inside a continued `RUN` | small | comment lines between backslash-continued lines, which Docker drops |
| `59-dev-and-prod-targets` | one file, dev and prod targets | medium | `ARG` before `FROM` reused in two `FROM` lines, four stages, two `EXPOSE` ports, `npm run build && npm prune` |
| `94-poor-secret-in-arg` | POOR: credentials as `ARG`/`ENV` and in a URL | small | untagged base, secret `ARG`, `ARG` default that is a password, `ENV` from `ARG`, a token in a git URL, `COPY . .`, shell-form `CMD` |
| `95-poor-heredoc-script` | POOR: a script written as a `RUN` here-document | medium | `RUN <<EOF` with a loop and branches, floating `python:3`, unpinned installs, no cleanup, root |

## Go (added after the first review)

| File | Case | Size | Good for |
| --- | --- | --- | --- |
| `60-go-dev` | development image with live reload and a debugger | medium | `go install tool@version`, a dev user, two `EXPOSE` ports, dev versus prod |
| `61-go-cgo` | Go service that needs CGO (SQLite) | medium | a libc runtime instead of `scratch`, `apt-get` in the build stage, `CGO_ENABLED=1` |
| `62-go-private-modules` | private modules through a BuildKit netrc secret | medium | `RUN --mount=type=secret` with `--mount=type=cache`, `ENV GOPRIVATE`, digest-pinned distroless |
| `63-go-test-and-healthcheck` | test stage and a scratch runtime | medium | `FROM build AS test`, `FROM scratch`, a health check that runs the service's own binary |

## Containers that run Bash scripts

The scripts these images run are in `scripts/`. They are the Bash flavour's own reference scripts (`bash/testdata/comfort/`), copied unchanged, and they pass all 170 rules of the Bash standard (checked with `bashcheck` on 21 November 2026). The Dockerfile only copies and executes them; it never contains their logic (decision in `CLAUDE.md`, "Open decisions", item 1).

| File | Case | Size | Good for |
| --- | --- | --- | --- |
| `20-bash-runner-small` | one small script as the entrypoint | small | `COPY --chmod`, script outside the file, `ENTRYPOINT` plus `CMD` arguments |
| `21-bash-runner-medium` | a health-check script against a volume | medium | `VOLUME`, `HEALTHCHECK NONE`, `ENV`, installing only the commands the script needs |
| `22-bash-runner-with-library` | a maintenance job importing `runtime.sh` | medium | two files copied side by side, `ARG UID`/`GID`, `install -d`, `ENV` with several values |
| `90-poor-bash-inline-complex` | POOR: a script built with `echo` inside `RUN` | medium | `ubuntu:latest`, a loop and branches in `RUN`, `chmod 777`, shell-form `CMD`, no `USER`, `apt-get` with no `--no-install-recommends` or list cleanup |
| `91-poor-bash-runner-root` | POOR: remote script piped into a shell | small | untagged base, `ADD` of a URL, `curl \| bash`, secret in `ENV`, `chmod -R 777`, `sh -c` in `CMD`, root user |

## Failures, near-misses and legacy files

Written to give every future rule a failing file and a guard against over-firing. The manifest is [FAILURES.md](FAILURES.md); the files are generated from a specification by `make_failures.py` so the manifest and the files agree.

| Folder | Count | What |
| --- | --- | --- |
| `failures/` | 69 | **single-defect** files: one good file with exactly one thing wrong (expected FAIL); two of them (`F-STRUCT-06`, `F-STRUCT-07`) were moved from the good set in phase B |
| `near-miss/` | 12 | files that look suspicious but conform (expected PASS), guarding rules against false positives |
| `legacy/` | 8 | realistic old-tutorial style files with many defects each, in different languages (expected FAIL) |

With the 43 files above (37 good or edge cases, 6 poor), the corpus is 132 Dockerfiles. The four Go files (60 to 63) and three Go failures (`F-SEC-06`, `F-PKG-07`, `F-LAYER-03`) were added on 21 November 2026. Phase B changed some good files to settle conflicts with the draft rules: 22, 09, 56, 30, 31, 40, 04 and 50 (see `docs/decisions/001-phase-b-rule-decisions.md`); 54 and 55 moved to `failures/`.

## Still to collect

More databases and message brokers, and further poor files for each rule family (one file per mistake, so each rule has a clean failing case). **Real public Dockerfiles are a validation step after the checker is built (Jon, 21 November 2026):** run the finished checker over real files from public projects, with their source URL, commit and licence recorded beside each, and see what it says. They are not used to draw the rules; that avoids carrying third-party licences into the corpus before the standard exists.
