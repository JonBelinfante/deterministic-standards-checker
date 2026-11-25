# syntax=docker/dockerfile:1
FROM python:3.12.4-slim-bookworm
COPY --link app /app
USER app
