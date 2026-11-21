# corpus: NEAR-MISS (expected PASS) "latest" appears in a comment and a label, not as a tag; origin: authored for this corpus
# Note: this image tracks the latest release of the upstream project, but is pinned below.
FROM python:3.12.4-slim-bookworm

LABEL org.opencontainers.image.description="Tracks the latest upstream 2.x release"

RUN useradd --system --uid 10001 --no-create-home svc
USER svc
CMD ["python", "-m", "http.server", "8000"]
