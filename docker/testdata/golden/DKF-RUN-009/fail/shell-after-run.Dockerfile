FROM python:3.12.4-slim-bookworm
RUN a | b
SHELL ["/bin/bash", "-o", "pipefail", "-c"]
