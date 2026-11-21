# corpus: SHELL set to bash with pipefail so a failing command in a pipe fails the build; size: small; origin: authored for this corpus
FROM debian:bookworm-20240612-slim

SHELL ["/bin/bash", "-o", "pipefail", "-c"]

RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl gnupg \
 && rm -rf /var/lib/apt/lists/*

ARG REPO_KEY_SHA256

RUN curl --fail --silent --show-error --output /tmp/repo.gpg https://example.com/keys/repo.gpg \
 && echo "${REPO_KEY_SHA256}  /tmp/repo.gpg" | sha256sum --check --strict \
 && gpg --dearmor --output /usr/share/keyrings/example.gpg /tmp/repo.gpg \
 && rm /tmp/repo.gpg

RUN useradd --system --uid 10001 --no-create-home svc
USER svc
CMD ["/usr/local/bin/service"]
