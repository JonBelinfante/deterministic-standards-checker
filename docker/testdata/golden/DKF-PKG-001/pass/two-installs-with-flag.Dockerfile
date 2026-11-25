FROM debian:bookworm-20240612-slim
RUN apt-get update && apt-get install -y --no-install-recommends curl && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*
