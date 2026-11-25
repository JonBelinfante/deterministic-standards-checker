FROM python:3.12.4-slim-bookworm AS other
SHELL ["/bin/bash", "-o", "pipefail", "-c"]
FROM python:3.12.4-slim-bookworm
RUN a | b
