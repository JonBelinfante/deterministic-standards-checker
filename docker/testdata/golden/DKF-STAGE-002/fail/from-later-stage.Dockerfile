FROM python:3.12.4-slim-bookworm
COPY --from=final /out /app
FROM python:3.12.4-slim-bookworm AS final
USER app
