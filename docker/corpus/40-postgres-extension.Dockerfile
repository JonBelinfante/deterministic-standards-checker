# corpus: official database image extended with an extension and init scripts; size: medium; origin: authored for this corpus
FROM postgres:16.3-bookworm

RUN apt-get update \
 && apt-get install -y --no-install-recommends postgresql-16-pgvector \
 && rm -rf /var/lib/apt/lists/*

COPY --chmod=0644 initdb/10-extensions.sql /docker-entrypoint-initdb.d/10-extensions.sql
COPY --chmod=0644 initdb/20-schema.sql /docker-entrypoint-initdb.d/20-schema.sql

# Passwords are files read through the *_FILE variables, never text in the image.
ENV POSTGRES_USER_FILE=/run/secrets/pg-user \
    POSTGRES_PASSWORD_FILE=/run/secrets/pg-password \
    POSTGRES_DB=appdb

USER postgres
EXPOSE 5432
HEALTHCHECK --interval=10s --timeout=3s --retries=5 \
  CMD ["pg_isready", "--username=postgres", "--dbname=appdb"]
