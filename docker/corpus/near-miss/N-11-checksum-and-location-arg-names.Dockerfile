# corpus: NEAR-MISS (expected PASS) ARG names that contain KEY or TOKEN but name a checksum or a place; origin: authored for this corpus
FROM debian:bookworm-20240612-slim

ARG REPO_KEY_SHA256
ARG TLS_KEY_PATH=/etc/ssl/private/service.key
ARG TOKEN_FILE=/run/secrets/api-token

RUN useradd --system --uid 10001 --no-create-home svc
USER svc
CMD ["/usr/bin/sleep", "infinity"]
