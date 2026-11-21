# corpus: NEAR-MISS (expected PASS) ENV names that only look sensitive (KEYCLOAK_URL, MONKEY); origin: authored for this corpus
FROM debian:bookworm-20240612-slim

ENV KEYCLOAK_URL=https://auth.example.com \
    MONKEY=banana \
    TOKENIZER_MODEL=small

RUN useradd --system --uid 10001 --no-create-home svc
USER svc
CMD ["/usr/bin/sleep", "infinity"]
