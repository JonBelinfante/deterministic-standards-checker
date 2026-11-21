# syntax=docker/dockerfile:1
# corpus: NEAR-MISS (expected PASS) a secret read from a mounted file, a *-file option, and Rails' dummy-key flag; origin: authored for this corpus
FROM debian:bookworm-20240612-slim

SHELL ["/bin/bash", "-o", "pipefail", "-c"]

ARG FILE_SHA256

RUN --mount=type=secret,id=api-token \
    curl --fail --silent --output /tmp/data.bin -H "Authorization: Bearer $(cat /run/secrets/api-token)" https://example.com/data.bin \
 && echo "${FILE_SHA256}  /tmp/data.bin" | sha256sum --check --strict

RUN SECRET_KEY_BASE_DUMMY=1 /usr/local/bin/precompile --password-file=/run/secrets/db-password

RUN useradd --system --uid 10001 --no-create-home svc
USER svc
CMD ["/usr/bin/sleep", "infinity"]
