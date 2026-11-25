FROM python:3.12.4-slim-bookworm
COPY --from=3 /out /app
USER app
