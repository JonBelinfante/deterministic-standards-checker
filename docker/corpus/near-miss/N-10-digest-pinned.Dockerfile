# corpus: NEAR-MISS (expected PASS) base image pinned by digest (the digest here is a placeholder showing the form only); origin: authored for this corpus
FROM python:3.12@sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa

RUN useradd --system --uid 10001 --no-create-home svc
USER svc
CMD ["python", "-m", "http.server", "8000"]
