# syntax=docker/dockerfile:1
FROM python:3.12.4-slim-bookworm
RUN --mount=type=cache,target=/root/.cache make
USER app
