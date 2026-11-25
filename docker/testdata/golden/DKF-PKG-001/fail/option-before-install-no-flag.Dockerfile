FROM debian:bookworm-20240612-slim
RUN apt-get update && apt-get -y install curl && rm -rf /var/lib/apt/lists/*
