# Failures manifest

Every file here that is expected to fail, and every near-miss that is expected to pass, with the one thing it is about. **Phase B rule: every rule in the standard must have at least one failing file below that breaks it, and every failing file must map to a rule or be recorded as not covered.** Candidate rule names are working titles from `NOTES.md`; they become real rule IDs in phase B.

## Single-defect files (expected: FAIL, one defect each)

69 files, each made from one good corpus file by changing exactly one thing (the defect), so a rule firing on it is unambiguous (two were moved from the good set and are whole-file failures). The first line of each file says what it was derived from.

| File | Derived from | Defect | Family | Candidate rule it breaks |
| --- | --- | --- | --- | --- |
| `failures/F-BASE-01-base-image-tag-is-latest.Dockerfile` | `01-python-web` | base image tag is `latest` | BASE | base image is pinned to a version |
| `failures/F-BASE-02-base-image-has-no-tag.Dockerfile` | `03-node-service` | base image has no tag | BASE | base image is pinned to a version |
| `failures/F-BASE-03-base-image-pinned-to-a-major-version-onl.Dockerfile` | `05-java-spring` | base image pinned to a major version only | BASE | base image is pinned to a patch version |
| `failures/F-BASE-04-arg-default-that-feeds-from-is-latest.Dockerfile` | `59-dev-and-prod-targets` | `ARG` default that feeds `FROM` is `latest` | BASE | base image is pinned to a version |
| `failures/F-STRUCT-05-buildkit-only-syntax-with-no-syntax-dire.Dockerfile` | `51-build-secret` | BuildKit-only syntax with no `# syntax=` directive | STRUCT | BuildKit-only syntax needs the syntax directive |
| `failures/F-BASE-05-arg-that-feeds-from-has-no-default.Dockerfile` | `59-dev-and-prod-targets` | `ARG` that feeds `FROM` has no default | BASE | an `ARG` used in `FROM` has a default |
| `failures/F-PKG-06-apk-add-without-no-cache.Dockerfile` | `04-go-static` | `apk add` without `--no-cache` | PKG | `apk add` uses `--no-cache` |
| `failures/F-SEC-06-private-module-token-passed-as-an-arg-an.Dockerfile` | `62-go-private-modules` | private-module token passed as an `ARG` and written into git configuration | SEC | no secret value in `ENV` or `ARG` |
| `failures/F-PKG-07-go-install-of-a-tool-at-latest.Dockerfile` | `60-go-dev` | `go install` of a tool at `@latest` | PKG | `go install` names a version, not `@latest` |
| `failures/F-LAYER-03-go-sources-copied-before-go-mod-download.Dockerfile` | `63-go-test-and-healthcheck` | Go sources copied before `go mod download` | LAYER | dependency manifests are copied before sources |
| `failures/F-RUN-07-a-pipe-in-run-with-no-pipefail.Dockerfile` | `35-cli-terraform` | a pipe in `RUN` with no `pipefail` | RUN | a pipe needs `pipefail` from a `SHELL` |
| `failures/F-SEC-07-a-password-attached-to-mysql-p-in-run.Dockerfile` | `36-cli-aws` | a password attached to `mysql -p` in `RUN` | SEC | no secret on a command line |
| `failures/F-SEC-08-broker-password-literal-in-cmd.Dockerfile` | `33-celery-worker` | `--broker-password=` literal in `CMD` | SEC | no secret on a command line |
| `failures/F-SEC-09-a-literal-bearer-token-in-a-header-argum.Dockerfile` | `36-cli-aws` | a literal bearer token in a header argument | SEC | no secret on a command line |
| `failures/F-SEC-10-curl-insecure.Dockerfile` | `36-cli-aws` | `curl --insecure` | SEC | verification is not switched off |
| `failures/F-SEC-11-env-git-ssl-no-verify-1.Dockerfile` | `01-python-web` | `ENV GIT_SSL_NO_VERIFY=1` | SEC | verification is not switched off |
| `failures/F-SEC-12-pip-install-trusted-host.Dockerfile` | `36-cli-aws` | `pip install --trusted-host` | SEC | verification is not switched off |
| `failures/F-USER-01-no-user-instruction-runs-as-root.Dockerfile` | `01-python-web` | no `USER` instruction (runs as root) | USER | image runs as a non-root user |
| `failures/F-USER-02-user-root.Dockerfile` | `01-python-web` | `USER root` | USER | image runs as a non-root user |
| `failures/F-USER-03-user-0-0-root-by-number.Dockerfile` | `04-go-static` | `USER 0:0` (root by number) | USER | image runs as a non-root user |
| `failures/F-USER-04-switches-back-to-root-after-the-service-.Dockerfile` | `02-python-multistage` | switches back to root after the service user | USER | last `USER` is not root |
| `failures/F-CMD-01-shell-form-cmd.Dockerfile` | `01-python-web` | shell-form `CMD` | CMD | `CMD` is in exec form |
| `failures/F-CMD-02-shell-form-entrypoint.Dockerfile` | `02-python-multistage` | shell-form `ENTRYPOINT` | CMD | `ENTRYPOINT` is in exec form |
| `failures/F-CMD-03-sh-c-wrapper-in-cmd.Dockerfile` | `03-node-service` | `sh -c` wrapper in `CMD` | CMD | no shell wrapper around the command |
| `failures/F-CMD-04-no-cmd-and-no-entrypoint.Dockerfile` | `34-batch-job` | no `CMD` and no `ENTRYPOINT` | CMD | image states what it runs |
| `failures/F-CMD-05-two-cmd-instructions-in-one-stage.Dockerfile` | `01-python-web` | two `CMD` instructions in one stage | CMD | one `CMD` per stage |
| `failures/F-PKG-01-apt-get-install-without-no-install-recom.Dockerfile` | `09-php-fpm` | `apt-get install` without `--no-install-recommends` | PKG | apt installs use `--no-install-recommends` |
| `failures/F-PKG-02-apt-lists-not-removed-in-the-same-layer.Dockerfile` | `21-bash-runner-medium` | apt lists not removed in the same layer | PKG | apt lists are removed in the same `RUN` |
| `failures/F-PKG-03-apt-get-update-in-its-own-run.Dockerfile` | `09-php-fpm` | `apt-get update` in its own `RUN` | PKG | `apt-get update` and `install` in one `RUN` |
| `failures/F-PKG-04-package-installed-without-a-version.Dockerfile` | `36-cli-aws` | package installed without a version | PKG | installed packages are pinned |
| `failures/F-PKG-05-npm-install-instead-of-npm-ci.Dockerfile` | `03-node-service` | `npm install` instead of `npm ci` | PKG | dependencies installed from the lockfile |
| `failures/F-COPY-01-add-of-a-local-file.Dockerfile` | `01-python-web` | `ADD` of a local file | COPY | `COPY` is used for local files |
| `failures/F-COPY-02-add-of-a-url.Dockerfile` | `10-c-program` | `ADD` of a URL | COPY | no `ADD` of a URL |
| `failures/F-COPY-03-whole-build-context-copied-into-the-runt.Dockerfile` | `02-python-multistage` | whole build context copied into the runtime image | COPY | `COPY` names what it copies |
| `failures/F-LAYER-01-sources-copied-before-dependencies-are-i.Dockerfile` | `01-python-web` | sources copied before dependencies are installed | LAYER | dependency manifests are copied before sources |
| `failures/F-LAYER-02-apt-install-and-cleanup-in-separate-laye.Dockerfile` | `11-cpp-service` | apt install and cleanup in separate layers | LAYER | apt lists are removed in the same `RUN` |
| `failures/F-RUN-01-remote-script-piped-into-a-shell.Dockerfile` | `36-cli-aws` | remote script piped into a shell | RUN | no pipe into a shell |
| `failures/F-RUN-02-six-commands-chained-in-one-run.Dockerfile` | `21-bash-runner-medium` | six commands chained in one `RUN` | RUN | `RUN` chains at most five commands |
| `failures/F-RUN-03-a-for-loop-in-run.Dockerfile` | `01-python-web` | a `for` loop in `RUN` | RUN | no loop in `RUN` |
| `failures/F-RUN-04-an-if-branch-in-run.Dockerfile` | `01-python-web` | an `if` branch in `RUN` | RUN | no branch in `RUN` |
| `failures/F-RUN-05-eval-in-run.Dockerfile` | `01-python-web` | `eval` in `RUN` | RUN | no `eval` |
| `failures/F-RUN-06-sudo-in-run.Dockerfile` | `36-cli-aws` | `sudo` in `RUN` | RUN | no `sudo` |
| `failures/F-SEC-01-secret-in-env.Dockerfile` | `01-python-web` | secret in `ENV` | SEC | no secret value in `ENV` or `ARG` |
| `failures/F-SEC-02-secret-as-an-arg-default.Dockerfile` | `02-python-multistage` | secret as an `ARG` default | SEC | no secret value in `ENV` or `ARG` |
| `failures/F-SEC-03-token-inside-a-url-in-run.Dockerfile` | `36-cli-aws` | token inside a URL in `RUN` | SEC | no credential in a URL |
| `failures/F-SEC-04-env-file-copied-into-the-image.Dockerfile` | `03-node-service` | `.env` file copied into the image | SEC | no secrets files copied in |
| `failures/F-SEC-05-registry-token-passed-as-arg-instead-of-.Dockerfile` | `51-build-secret` | registry token passed as `ARG` instead of a build secret | SEC | credentials use `--mount=type=secret` |
| `failures/F-HLTH-01-server-image-expose-with-no-healthcheck.Dockerfile` | `30-spa-nginx` | server image (`EXPOSE`) with no `HEALTHCHECK` | HLTH | images that expose a port have a `HEALTHCHECK` |
| `failures/F-HLTH-02-healthcheck-that-always-succeeds-true.Dockerfile` | `08-ruby-rails` | `HEALTHCHECK` that always succeeds (`\|\| true`) | HLTH | `HEALTHCHECK` can fail |
| `failures/F-STAGE-01-build-tools-and-sources-left-in-the-runt.Dockerfile` | `04-go-static` | build tools and sources left in the runtime image (single stage) | STAGE | runtime image does not carry the build toolchain |
| `failures/F-STAGE-02-copy-from-names-a-stage-that-does-not-ex.Dockerfile` | `02-python-multistage` | `COPY --from` names a stage that does not exist | STAGE | `COPY --from` names a defined stage |
| `failures/F-STAGE-03-a-stage-that-nothing-uses.Dockerfile` | `02-python-multistage` | a stage that nothing uses | STAGE | every stage is used |
| `failures/F-STAGE-04-two-stages-with-the-same-name.Dockerfile` | `02-python-multistage` | two stages with the same name | STAGE | stage names are unique |
| `failures/F-LBL-01-labels-that-are-not-namespaced.Dockerfile` | `02-python-multistage` | labels that are not namespaced | LBL | label keys are namespaced |
| `failures/F-ENV-01-legacy-env-key-value-form.Dockerfile` | `01-python-web` | legacy `ENV KEY value` form | ENVARG | `ENV` uses `KEY=value` |
| `failures/F-ENV-02-arg-used-in-a-stage-that-does-not-declar.Dockerfile` | `02-python-multistage` | `ARG` used in a stage that does not declare it | ENVARG | an `ARG` is declared in the stage that uses it |
| `failures/F-MODE-01-chmod-777.Dockerfile` | `21-bash-runner-medium` | `chmod 777` | MODE | no world-writable modes |
| `failures/F-MISC-01-expose-22-ssh.Dockerfile` | `01-python-web` | `EXPOSE 22` (SSH) | MISC | no `EXPOSE` of an administration port |
| `failures/F-MISC-02-relative-workdir.Dockerfile` | `01-python-web` | relative `WORKDIR` | MISC | `WORKDIR` is absolute |
| `failures/F-MISC-03-no-workdir-files-land-in.Dockerfile` | `01-python-web` | no `WORKDIR` (files land in `/`) | MISC | a `WORKDIR` is set before files are copied |
| `failures/F-MISC-04-cd-inside-run-instead-of-workdir.Dockerfile` | `01-python-web` | `cd` inside `RUN` instead of `WORKDIR` | MISC | no `cd` in `RUN` |
| `failures/F-PARSE-01-instructions-in-lower-case.Dockerfile` | `01-python-web` | instructions in lower case | PARSE | instruction keywords are upper case |
| `failures/F-PARSE-02-a-misspelt-instruction-rum.Dockerfile` | `01-python-web` | a misspelt instruction (`RUM`) | PARSE | file parses (unparseable input fails under its own rule) |
| `failures/F-PARSE-03-first-instruction-is-not-from.Dockerfile` | `01-python-web` | first instruction is not `FROM` | PARSE | file starts with `FROM` (or `ARG`) |
| `failures/F-PARSE-04-crlf-line-endings.Dockerfile` | `01-python-web` | CRLF line endings | PARSE | LF line endings |
| `failures/F-PARSE-05-utf-8-byte-order-mark.Dockerfile` | `01-python-web` | UTF-8 byte-order mark | PARSE | no byte-order mark |
| `failures/F-PARSE-06-no-final-newline.Dockerfile` | `01-python-web` | no final newline | PARSE | file ends with a newline |
| `failures/F-STRUCT-06-onbuild-base.Dockerfile` | `(moved from the good set)` | `ONBUILD` instruction | STRUCT | no `ONBUILD` |
| `failures/F-STRUCT-07-windows-base-image.Dockerfile` | `(moved from the good set)` | Windows base image and `# escape=` backtick (unsupported by version 1, not wrong) | STRUCT | version 1 judges Linux images only |

## Near-miss files (expected: PASS)

12 files that look suspicious but conform. Each guards a rule against firing where it should not.

| File | What looks wrong | Rule it guards |
| --- | --- | --- |
| `near-miss/N-01-checksum-download.Dockerfile` | a download in `RUN` verified with `sha256sum` in the same `RUN` | no `ADD` of a URL; downloads are verified |
| `near-miss/N-02-heredoc-text-looks-like-shell.Dockerfile` | `COPY` here-document whose body contains shell-looking text | a `COPY` here-document body is data, never judged as shell |
| `near-miss/N-03-five-command-chain.Dockerfile` | a `RUN` chain of exactly five commands | `RUN` chains at most five commands (the limit is inclusive) |
| `near-miss/N-04-lookalike-secret-names.Dockerfile` | `ENV` names that merely contain a sensitive word | a name is sensitive only when a whole `_` part is a sensitive word |
| `near-miss/N-05-secret-file-path.Dockerfile` | sensitive `ENV` names whose value is a path under `/run/secrets/` | a sensitive name may hold a path under `/run/secrets/` |
| `near-miss/N-06-latest-in-comment-and-label.Dockerfile` | the word `latest` in a comment and a label value, not in `FROM` | `latest` is judged only where it is a tag |
| `near-miss/N-07-pipe-words-in-comment.Dockerfile` | `curl \| sh` written in a comment and a `LABEL`, not in a `RUN` | comments and labels are not judged as commands |
| `near-miss/N-08-add-local-archive.Dockerfile` | `ADD` of a local archive that Docker should unpack | `ADD` is allowed for a local archive that is extracted |
| `near-miss/N-09-from-scratch.Dockerfile` | `FROM scratch` | `scratch` needs no tag |
| `near-miss/N-10-digest-pinned.Dockerfile` | base image pinned by digest instead of a tag | a digest pins as well as a patch tag |
| `near-miss/N-11-checksum-and-location-arg-names.Dockerfile` | `ARG` names that contain a sensitive word but end in a checksum or location word | a name ending `_SHA256`, `_SHA512`, `_CHECKSUM`, `_DIGEST`, `_FILE`, `_PATH` or `_DIR` is not a secret |
| `near-miss/N-12-secret-by-reference-and-flags.Dockerfile` | secrets passed by reference or by file path, and a flag whose name looks sensitive | SEC-005 reports a literal secret only; a reference, a `/run/secrets/` path, a `*-file` option and a flag value (`1`, `true`) are not secrets |

## Legacy-style bad files (expected: FAIL, many defects)

8 realistic old-tutorial style files, many defects each, in different languages. They test that a whole bad file reports every problem, not only the first.

| File | Defects |
| --- | --- |
| `legacy/L-01-python-flask-tutorial.Dockerfile` | python:3, `COPY . .`, root, port 5000, `python app.py` |
| `legacy/L-02-node-express-tutorial.Dockerfile` | node:latest, `npm install`, legacy `ENV`, root, `npm start` |
| `legacy/L-03-tomcat-war.Dockerfile` | tomcat:9, `ADD` of a war, `chmod 777`, root, no health check |
| `legacy/L-04-php-apache-wordpress.Dockerfile` | php:apache, many packages, `chown -R`, DB password in `ENV`, root |
| `legacy/L-05-golang-single-stage.Dockerfile` | old `golang:1.12`, `go get`, single stage, root, `./app` |
| `legacy/L-06-ubuntu-with-ssh.Dockerfile` | ubuntu:16.04, sshd, root password set with `chpasswd`, `EXPOSE 22` |
| `legacy/L-07-ruby-sinatra.Dockerfile` | ruby:2.5, `bundle install` for development, `COPY .`, root |
| `legacy/L-08-cron-in-container.Dockerfile` | ubuntu, cron started with `tail -f`, crontab written with `echo`, shell-form `CMD` |

## Earlier poor files (expected: FAIL, many defects)

| File | Defects |
| --- | --- |
| `90-poor-bash-inline-complex` | unpinned base, loop and branches in `RUN`, `chmod 777`, shell-form `CMD`, root |
| `91-poor-bash-runner-root` | untagged base, `ADD` of a URL, `curl \| bash`, secret in `ENV`, `chmod -R 777`, `sh -c` in `CMD`, root |
| `92-poor-nginx-latest` | untagged base, `COPY . .`, `chmod -R 777`, no health check, root |
| `93-poor-ci-image` | `latest`, token in `ENV`, legacy `ENV`, `ADD` of a URL, huge `RUN` with pipe into shell, loop and branch, shell-form `CMD`, root |
| `94-poor-secret-in-arg` | untagged base, secret `ARG`, password `ARG` default, `ENV` from `ARG`, token in a URL, `COPY . .`, shell-form `CMD` |
| `95-poor-heredoc-script` | floating tag, `RUN` here-document with loop and branches, no cleanup, root, shell-form `CMD` |

## Decided in phase B (Jon, 21 November 2026)

| Case | Decision |
| --- | --- |
| `ONBUILD` base image | banned (STRUCT-006); the file is `failures/F-STRUCT-06-...` |
| Windows container | out of scope for version 1 (STRUCT-007); the file is `failures/F-STRUCT-07-...` |
| `SHELL` with `pipefail` (`56`) | stays a good file; shell rules apply only when the effective shell is `/bin/sh` or bash |
| Shell-form `HEALTHCHECK` (`08`) | allowed; the health-check rule judges only a check that cannot fail |

## Coverage by family

| Family | Single-defect files |
| --- | --- |
| BASE | 5 |
| CMD | 5 |
| COPY | 3 |
| ENVARG | 2 |
| HLTH | 2 |
| LAYER | 3 |
| LBL | 1 |
| MISC | 4 |
| MODE | 1 |
| PARSE | 6 |
| PKG | 7 |
| RUN | 7 |
| SEC | 12 |
| STAGE | 4 |
| STRUCT | 3 |
| USER | 4 |
