# corpus: FAIL (PKG) derived from 21-bash-runner-medium: apt lists not removed in the same layer; origin: authored for this corpus
FROM debian:bookworm-20240612-slim

LABEL org.opencontainers.image.title="disk-check" \
      org.opencontainers.image.description="Fails when a mounted volume is fuller than a limit"

RUN apt-get update \
 && apt-get install -y --no-install-recommends gawk \
 && useradd --system --uid 10001 --no-create-home checker

COPY --chmod=0755 scripts/disk-check.sh /usr/local/bin/disk-check.sh

ENV RUN_LOG_DIR=/tmp

USER checker
VOLUME ["/data"]
WORKDIR /data

HEALTHCHECK NONE
ENTRYPOINT ["/usr/local/bin/disk-check.sh"]
CMD ["--max-percent", "90"]
