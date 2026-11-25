FROM python:3.12.4-slim-bookworm AS build
COPY . .
FROM python:3.12.4-slim-bookworm
COPY . /app
