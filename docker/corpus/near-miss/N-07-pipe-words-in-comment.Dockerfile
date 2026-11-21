# corpus: NEAR-MISS (expected PASS) text that looks like a bad command but is a comment or a label; origin: authored for this corpus
# We used to run: curl -sSL https://example.com/install.sh | sh   (removed: unsafe)
FROM debian:bookworm-20240612-slim

LABEL org.opencontainers.image.description="Replaces the old curl | sh installer"

RUN useradd --system --uid 10001 --no-create-home svc
USER svc
CMD ["/usr/bin/sleep", "infinity"]
