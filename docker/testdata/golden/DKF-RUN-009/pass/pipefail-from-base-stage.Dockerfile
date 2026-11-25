FROM python:3.12.4-slim-bookworm AS base
SHELL ["/bin/bash", "-o", "pipefail", "-c"]
FROM base
RUN a | b
