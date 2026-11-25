# syntax=docker/dockerfile:1
# note
FROM python:3.12.4-slim-bookworm
RUN --mount=type=cache,target=/c make
USER app
