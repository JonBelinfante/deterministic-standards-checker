FROM python:3.12.4-slim-bookworm AS build
USER app
FROM python:3.12.4-slim-bookworm
RUN echo hi
