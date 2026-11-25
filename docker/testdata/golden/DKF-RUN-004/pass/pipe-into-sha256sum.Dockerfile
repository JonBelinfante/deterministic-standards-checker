FROM python:3.12.4-slim-bookworm
RUN echo "d  f" | sha256sum --check
