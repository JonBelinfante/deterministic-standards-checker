FROM debian:bookworm-20240612-slim
RUN apt-get update && apt-get -y install --no-install-recommends curl && rm -rf /var/lib/apt/lists/*
