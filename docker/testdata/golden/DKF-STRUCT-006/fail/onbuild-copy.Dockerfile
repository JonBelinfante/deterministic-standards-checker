FROM python:3.12.4-slim-bookworm
ONBUILD COPY . /app
USER app
