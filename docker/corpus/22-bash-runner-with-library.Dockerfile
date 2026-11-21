# corpus: container that runs a Bash maintenance job that imports the standard's runtime library (scripts/rotate-logs.sh, scripts/runtime.sh); size: medium; origin: authored for this corpus
FROM debian:bookworm-20240612-slim

ARG UID=10001
ARG GID=10001

RUN apt-get update \
 && apt-get install -y --no-install-recommends gawk \
 && rm -rf /var/lib/apt/lists/*

RUN groupadd --system --gid "${GID}" jobs \
 && useradd --system --uid "${UID}" --gid jobs --no-create-home jobs \
 && install -d -o jobs -g jobs -m 0750 /var/log/app /var/lib/jobs

# The script imports runtime.sh from its own folder, so both go in the same place.
COPY --chmod=0755 scripts/rotate-logs.sh /opt/jobs/rotate-logs.sh
COPY --chmod=0644 scripts/runtime.sh /opt/jobs/runtime.sh

ENV RUN_LOG_DIR=/var/lib/jobs \
    LOG_DIR=/var/log/app

USER jobs
VOLUME ["/var/log/app"]
ENTRYPOINT ["/opt/jobs/rotate-logs.sh"]
CMD ["--keep-days", "14"]
