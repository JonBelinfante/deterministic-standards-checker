FROM python:3.12.4-slim-bookworm AS build
FROM python:3.12.4-slim-bookworm
COPY --from=biuld /out /app
USER app
