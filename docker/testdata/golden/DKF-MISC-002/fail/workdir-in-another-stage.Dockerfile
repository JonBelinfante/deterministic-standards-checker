FROM python:3.12.4-slim-bookworm AS other
WORKDIR /app
FROM python:3.12.4-slim-bookworm
COPY app.py ./
