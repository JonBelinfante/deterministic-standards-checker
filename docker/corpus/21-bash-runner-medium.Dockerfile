# corpus: container that runs a Bash health check against a volume (scripts/disk-check.sh); size: medium; origin: authored for this corpus
FROM debian:bookworm-20240612-slim

LABEL org.opencontainers.image.title="disk-check" \
      org.opencontainers.image.description="Fails when a mounted volume is fuller than a limit"

RUN apt-get update \
 && apt-get install -y --no-install-recommends gawk \
 && rm -rf /var/lib/apt/lists/* \
 && useradd --system --uid 10001 --no-create-home checker

COPY --chmod=0755 scripts/disk-check.sh /usr/local/bin/disk-check.sh

ENV RUN_LOG_DIR=/tmp

USER checker
VOLUME ["/data"]
WORKDIR /data

HEALTHCHECK NONE
ENTRYPOINT ["/usr/local/bin/disk-check.sh"]
CMD ["--max-percent", "90"]
