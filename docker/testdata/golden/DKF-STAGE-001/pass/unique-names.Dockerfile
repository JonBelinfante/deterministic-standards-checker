FROM python:3.12.4-slim-bookworm AS build
FROM python:3.12.4-slim-bookworm AS runtime
USER app
