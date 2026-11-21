# corpus: a package list with comment lines inside one backslash-continued RUN (valid, and hard for a line parser); size: small; origin: authored for this corpus
FROM debian:bookworm-20240612-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      # networking
      ca-certificates \
      curl \
      # diagnostics
      procps \
      strace \
 && rm -rf /var/lib/apt/lists/*

RUN useradd --system --uid 10001 --no-create-home diag
USER diag
CMD ["sleep", "infinity"]
