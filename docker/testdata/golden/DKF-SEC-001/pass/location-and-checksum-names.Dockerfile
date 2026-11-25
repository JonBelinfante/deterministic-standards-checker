FROM python:3.12.4-slim-bookworm
ARG REPO_KEY_SHA256
ENV TLS_KEY_PATH=/etc/tls/key
ENV POSTGRES_PASSWORD_FILE=/run/secrets/pg
