FROM python:3.12.4-slim-bookworm
FROM python:3.12.4-slim-bookworm
COPY --from=0 /out /app
USER app
