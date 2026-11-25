FROM python:3.12.4-slim-bookworm
COPY . .
FROM python:3.12.4-slim-bookworm
COPY --from=0 /app /app
