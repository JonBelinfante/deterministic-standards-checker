# corpus: NEAR-MISS (expected PASS) *_FILE variables pointing at /run/secrets, the Compose standard's pattern; origin: authored for this corpus
FROM postgres:16.3-bookworm

ENV POSTGRES_PASSWORD_FILE=/run/secrets/pg-password \
    POSTGRES_USER_FILE=/run/secrets/pg-user

USER postgres
EXPOSE 5432
HEALTHCHECK --interval=10s --timeout=3s CMD ["pg_isready"]
