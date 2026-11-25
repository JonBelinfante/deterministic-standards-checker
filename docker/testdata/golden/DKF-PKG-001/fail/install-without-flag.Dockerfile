FROM debian:bookworm-20240612-slim
RUN apt-get update \
 && apt-get install -y  curl \
 && rm -rf /var/lib/apt/lists/*
USER app
