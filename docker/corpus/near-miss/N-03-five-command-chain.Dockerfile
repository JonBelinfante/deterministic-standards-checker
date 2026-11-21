# corpus: NEAR-MISS (expected PASS) five commands in one RUN, the stated limit; origin: authored for this corpus
FROM debian:bookworm-20240612-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates \
 && update-ca-certificates \
 && rm -rf /var/lib/apt/lists/* \
 && useradd --system --uid 10001 --no-create-home svc

USER svc
CMD ["/usr/bin/sleep", "infinity"]
