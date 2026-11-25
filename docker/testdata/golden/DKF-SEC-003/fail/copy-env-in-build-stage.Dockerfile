FROM python:3.12.4-slim-bookworm AS build
COPY .env ./
FROM python:3.12.4-slim-bookworm
